namespace BotwCoopLauncher;

static class Program
{
    /// <summary>
    /// Options (essais) : --data-dir &lt;dossier de donnees Ryujinx&gt; (au lieu de celui detecte),
    /// --mod-zip &lt;archive locale&gt; (au lieu de la derniere release GitHub), --work-dir &lt;dossier&gt;
    /// (au lieu de %LOCALAPPDATA%\BotwCoop). Sans fenetre : --install-now --ryujinx &lt;exe&gt;
    /// --base &lt;nsp&gt; --update &lt;nsp&gt; [--guest &lt;adresse&gt;] [--password &lt;mdp&gt;] ; journal dans
    /// &lt;work-dir&gt;\install.log, code de sortie 0 si tout s'est bien passe. --update-if-needed :
    /// meme verification que le bouton « Jouer » (installe la derniere version si elle differe), sans lancer le jeu.
    /// --screenshot &lt;png&gt; [--page main|settings|log] : essai, enregistre la fenetre et ferme.
    /// --relay-test &lt;s&gt; : essai, lance le relais comme « Jouer » (hote) pendant s secondes.
    /// </summary>
    [STAThread]
    static int Main(string[] args)
    {
        if (args.Length > 0 && args[0] == "--partner-hud")
        {
            if (args.Length is < 3 or > 4 || !int.TryParse(args[1], out int pid) || pid <= 0
                || !ushort.TryParse(args[2], out ushort port) || port == 0)
                return 2;
            ApplicationConfiguration.Initialize();
            return PartnerHud.Run(pid, port, args.Length == 4 ? args[3] : "");
        }
        string dataDir = null, zip = null, ryujinx = null, baseNsp = null, update = null, guest = null, password = null;
        bool headless = false, updateOnly = false, rollback = false;
        string screenshot = null, page = "main";
        int relayTest = 0, duoTest = 0;
        for (int i = 0; i < args.Length; i++)
        {
            string Next() => i + 1 < args.Length ? args[++i] : "";
            switch (args[i])
            {
                case "--data-dir": dataDir = Next(); break;
                case "--mod-zip": zip = Next(); break;
                case "--work-dir": Settings.WorkDirOverride = Path.GetFullPath(Next()); break;
                case "--install-now": headless = true; break;
                case "--update-if-needed": headless = true; updateOnly = true; break;
                case "--rollback": headless = true; updateOnly = true; rollback = true; break;
                case "--screenshot": screenshot = Next(); break;
                case "--page": page = Next(); break;
                case "--relay-test": relayTest = int.Parse(Next()); break;
                case "--duo-test": duoTest = int.Parse(Next()); break;
                case "--present-test":
                    // Essai : presentation Immediate posee puis remise dans le qt-config.ini d'un dossier Eden.
                    var presentDir = Next();
                    Eden.ApplyImmediatePresent(presentDir, Console.WriteLine);
                    Eden.RestorePresent(presentDir, Console.WriteLine);
                    return 0;
                case "--pack-logs":
                {
                    // Essai : archive des journaux dans le dossier donne (au lieu du Bureau).
                    var dir = Path.GetFullPath(Next());
                    Directory.CreateDirectory(dir);
                    Console.WriteLine(Setup.PackLogs(Settings.Load(), dir));
                    return 0;
                }
                case "--test-connection":
                {
                    // Essai : meme verification que le bouton « Tester » ; resultat dans test-connexion.log.
                    var (ok, message) = Setup.TestRelayAsync(Next()).GetAwaiter().GetResult();
                    Directory.CreateDirectory(Settings.WorkDir);
                    File.AppendAllText(Path.Combine(Settings.WorkDir, "test-connexion.log"), (ok ? "OK " : "ECHEC ") + message + Environment.NewLine);
                    return ok ? 0 : 2;
                }
                case "--ryujinx": ryujinx = Next(); break;
                case "--base": baseNsp = Next(); break;
                case "--update": update = Next(); break;
                case "--guest": guest = Next(); break;
                case "--password": password = Next(); break;
            }
        }
        if (relayTest > 0)
            return RelayTest(relayTest);
        if (duoTest > 0)
            return DuoTest(duoTest, dataDir);
        if (headless)
            return InstallHeadless(dataDir, zip, ryujinx, baseNsp, update, guest, password, updateOnly, rollback);
        ApplicationConfiguration.Initialize();
        var form = new MainForm(dataDir, zip);
        if (screenshot != null)
            // Essai : capture de la fenetre apres chargement (icone, captures), puis fermeture.
            form.Shown += async (_, _) => await form.SaveScreenshotAsync(screenshot, 6000, page);
        Application.Run(form);
        return 0;
    }

    /// <summary>Essai : relais lance comme par « Jouer » (hote), garde N secondes, puis arrete ; journal relay-test.log.</summary>
    static int RelayTest(int seconds)
    {
        Directory.CreateDirectory(Settings.WorkDir);
        using var log = new StreamWriter(Path.Combine(Settings.WorkDir, "relay-test.log"), false) { AutoFlush = true };
        var s = Settings.Load();
        s.Host = true;
        try
        {
            var setup = new Setup(line => log.WriteLine(line), _ => { });
            using var relay = setup.StartRelay(s);
            Thread.Sleep(seconds * 1000);
            var stopped = Setup.StopRelay(relay);
            var save = Setup.ReadCoopSave();
            log.WriteLine($"sauvegarde : existe={save.Exists} progression={save.Progress} lune={save.MoonFlags} ({Setup.CoopSavePath})");
            return stopped ? 0 : 1;
        }
        catch (Exception e)
        {
            log.WriteLine("ERREUR : " + e);
            return 1;
        }
    }

    /// <summary>
    /// Essai : « Jouer » en mode deux joueurs sur ce PC (relais, joueur 1, joueur 2), garde les jeux
    /// N secondes puis ferme tout ; journal duo-test.log (identifiants des processus en tete).
    /// </summary>
    static int DuoTest(int seconds, string dataDir)
    {
        Directory.CreateDirectory(Settings.WorkDir);
        using var log = new StreamWriter(Path.Combine(Settings.WorkDir, "duo-test.log"), false) { AutoFlush = true };
        var s = Settings.Load();
        s.Host = true;
        s.LocalDuo = true;
        var started = new List<System.Diagnostics.Process>();
        try
        {
            var setup = new Setup(line => log.WriteLine(line), _ => { });
            setup.ApplyPartySettings(s, dataDir);
            started.Add(setup.StartRelay(s));
            started.AddRange(setup.StartLocalDuoAsync(s, dataDir).GetAwaiter().GetResult());
            log.WriteLine("pids " + string.Join(' ', started.Skip(1).Select(p => p.Id)));
            Thread.Sleep(seconds * 1000);
            return 0;
        }
        catch (Exception e)
        {
            log.WriteLine("ERREUR : " + e);
            return 1;
        }
        finally
        {
            for (int i = 0; i < started.Count; i++)
            {
                using var p = started[i];
                try
                {
                    if (i == 0)
                    {
                        if (!Setup.StopRelay(p))
                            log.WriteLine("Le relais s’est arrêté sans confirmer la sauvegarde de la partie.");
                    }
                    else if (!p.HasExited)
                    {
                        p.Kill();
                        // Sous Windows, Kill peut revenir avant la liberation de l'executable.
                        // La prochaine preparation d'Eden doit pouvoir ecrire dans la copie de J2.
                        if (!p.WaitForExit(5000))
                            log.WriteLine($"L'emulateur {p.Id} ne s'est pas ferme dans le delai.");
                    }
                }
                catch (Exception)
                {
                    // Deja ferme.
                }
            }
            log.WriteLine("ferme");
        }
    }

    static int InstallHeadless(string dataDir, string zip, string ryujinx, string baseNsp, string update, string guest, string password, bool updateOnly,
        bool rollback = false)
    {
        Directory.CreateDirectory(Settings.WorkDir);
        var logPath = Path.Combine(Settings.WorkDir, "install.log");
        using var log = new StreamWriter(logPath, false) { AutoFlush = true };
        var s = Settings.Load();
        s.RyujinxExe = ryujinx ?? s.RyujinxExe;
        s.BaseNsp = baseNsp ?? s.BaseNsp;
        s.UpdateNsp = update ?? s.UpdateNsp;
        s.Host = guest == null ? (updateOnly ? s.Host : true) : false;
        s.RelayAddress = guest ?? (updateOnly ? s.RelayAddress : "");
        s.Password = password ?? (updateOnly ? s.Password : "");
        try
        {
            var setup = new Setup(line => log.WriteLine(line), p => log.WriteLine($"[{p} %]"));
            var options = new Setup.Options { Settings = s, DataDirOverride = dataDir, LocalModZip = zip };
            if (rollback)
                // Reglages gardes (updateOnly), version precedente reinstallee depuis son archive.
                log.WriteLine(setup.RollbackAsync(options).GetAwaiter().GetResult());
            else if (updateOnly)
                // Meme etape que le bouton « Jouer », sans lancer le jeu.
                log.WriteLine(setup.UpdateIfNeededAsync(options).GetAwaiter().GetResult() ? "MIS A JOUR" : "DEJA A JOUR");
            else
                setup.InstallAsync(options).GetAwaiter().GetResult();
            log.WriteLine("OK");
            return 0;
        }
        catch (Exception e)
        {
            log.WriteLine("ERREUR : " + e);
            return 1;
        }
    }
}
