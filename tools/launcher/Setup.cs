using System.Diagnostics;
using System.IO.Compression;
using System.Net;
using System.Net.Http.Headers;
using System.Net.NetworkInformation;
using System.Net.Sockets;
using System.Reflection;
using System.Security.Cryptography;
using System.Text;
using System.Text.Json;
using System.Text.Json.Nodes;
using LibHac.Common;
using LibHac.Common.Keys;
using LibHac.Fs;
using LibHac.Fs.Fsa;
using LibHac.FsSystem;
using LibHac.Spl;
using LibHac.Tools.Es;
using LibHac.Tools.Fs;
using LibHac.Tools.FsSystem;
using LibHac.Tools.FsSystem.NcaUtils;
using LibHac.Tools.FsSystem.RomFs;
using Path = System.IO.Path;

namespace BotwCoopLauncher;

/// <summary>Une version publiee du mod (release GitHub du depot public).</summary>
public sealed class Release
{
    public string Tag = "";
    public string ModZipUrl = "";
    public string LauncherUrl = "";
    /// <summary>
    /// Version de l'executable joint, lue dans l'asset launcher.json ({"version": "a.b.c"}) ; elle ne
    /// change que si le launcher a change (tools/make-release.ps1). Absente : etiquette de la release.
    /// </summary>
    public Version LauncherVersion;
    public Version Version => ParseVersion(Tag);

    public static Version ParseVersion(string tag)
    {
        var t = (tag ?? "").Trim().TrimStart('v', 'V');
        return Version.TryParse(t, out var v) ? v : new Version(0, 0);
    }
}

/// <summary>
/// Installation du mod : telechargement de la release, lecture des fichiers du jeu de l'utilisateur,
/// generation des fichiers du mod (scripts Python du projet), copie dans Ryujinx.
/// </summary>
public sealed class Setup
{
    /// <summary>Depot public du mod (releases : botw-coop-mod.zip et BotwCoopLauncher.exe).</summary>
    public const string Repo = "dorianskyfr/BOTW-COOP-mod";
    public const string TitleId = "01007ef00011e000";

    /// <summary>Python portable officiel (python.org), meme version que celle des essais du projet.</summary>
    const string PythonZipUrl = "https://www.python.org/ftp/python/3.12.10/python-3.12.10-embed-amd64.zip";
    /// <summary>Installeur officiel de pip (PyPA).</summary>
    const string GetPipUrl = "https://bootstrap.pypa.io/get-pip.py";
    /// <summary>Paquets PyPI utilises par les scripts, versions des essais du projet.</summary>
    static readonly string[] PythonPackages = { "oead==1.3.0", "rstb==1.2.2" };

    /// <summary>Fichiers du jeu lus par les scripts (README, « Liste blanche des drapeaux »).</summary>
    static readonly string[] RomfsPrefixes =
    {
        "/Pack/Bootup.pack", "/Pack/Bootup_EUfr.pack",
        "/Actor/Pack/Npc_DungeonPriest001.sbactorpack", "/Actor/Pack/PauseMenuPlayer.sbactorpack",
        "/Actor/Pack/Armor_", "/Actor/Pack/Weapon_", "/Model/Armor_",
        "/Actor/ActorInfo.product.sbyml", "/System/Resource/ResourceSizeTable.product.srsizetable",
        "/Event/Demo",
    };

    static readonly string[] QuestAuditPrefixes = { "/Pack/TitleBG.pack", "/Map/MainField/" };

    readonly Action<string> _log;
    readonly Action<int> _progress;
    static readonly HttpClient Http = CreateHttp();

    public Setup(Action<string> log, Action<int> progress)
    {
        _log = log;
        _progress = progress;
    }

    static HttpClient CreateHttp()
    {
        var http = new HttpClient { Timeout = TimeSpan.FromMinutes(10) };
        // Nom de client generique (GitHub exige un User-Agent) ; aucune donnee personnelle.
        http.DefaultRequestHeaders.UserAgent.Add(new ProductInfoHeaderValue("BotwCoopLauncher", LauncherVersion.ToString()));
        return http;
    }

    public static Version LauncherVersion => Assembly.GetExecutingAssembly().GetName().Version ?? new Version(0, 0);

    internal static string Work => Settings.WorkDir;

    // ---- Releases ----

    public async Task<Release> GetLatestReleaseAsync()
    {
        using var req = new HttpRequestMessage(HttpMethod.Get, $"https://api.github.com/repos/{Repo}/releases/latest");
        req.Headers.Accept.Add(new MediaTypeWithQualityHeaderValue("application/vnd.github+json"));
        using var resp = await Http.SendAsync(req);
        if (resp.StatusCode == System.Net.HttpStatusCode.NotFound)
            return null; // pas encore de release publiee
        resp.EnsureSuccessStatusCode();
        var json = JsonNode.Parse(await resp.Content.ReadAsStringAsync());
        var rel = new Release { Tag = (string)json?["tag_name"] ?? "" };
        string infoUrl = null;
        foreach (var a in json?["assets"]?.AsArray() ?? new JsonArray())
        {
            var name = (string)a?["name"] ?? "";
            var url = (string)a?["browser_download_url"] ?? "";
            if (!url.StartsWith($"https://github.com/{Repo}/releases/download/", StringComparison.Ordinal))
                continue; // on ne telecharge que depuis les releases du depot
            if (name.Equals("botw-coop-mod.zip", StringComparison.OrdinalIgnoreCase))
                rel.ModZipUrl = url;
            else if (name.Equals("BotwCoopLauncher.exe", StringComparison.OrdinalIgnoreCase))
                rel.LauncherUrl = url;
            else if (name.Equals("launcher.json", StringComparison.OrdinalIgnoreCase))
                infoUrl = url;
        }
        if (infoUrl != null)
        {
            try
            {
                var info = JsonNode.Parse(await Http.GetStringAsync(infoUrl));
                rel.LauncherVersion = Release.ParseVersion((string)info?["version"]);
            }
            catch (Exception)
            {
                // Illisible : on retombe sur l'etiquette de la release.
            }
        }
        return rel;
    }

    /// <summary>
    /// Avant de jouer : installe la derniere version du mod si celle installee est differente
    /// (le relais refuse deux versions differentes). Renvoie vrai si une mise a jour a ete installee.
    /// Sans reseau, on garde la version installee.
    /// </summary>
    public async Task<bool> UpdateIfNeededAsync(Options o)
    {
        if (!string.IsNullOrEmpty(o.LocalModZip))
            return false;
        Release rel;
        try
        {
            rel = await GetLatestReleaseAsync();
        }
        catch (Exception e)
        {
            _log("Vérification de la version du mod impossible (" + e.Message + ") : on garde " + o.Settings.InstalledVersion + ".");
            return false;
        }
        if (rel == null || string.IsNullOrEmpty(rel.ModZipUrl) || rel.Tag == o.Settings.InstalledVersion)
        {
            _log($"Mod à jour ({o.Settings.InstalledVersion}).");
            return false;
        }
        if (o.Settings.HoldVersion)
        {
            _log($"Version {o.Settings.InstalledVersion} gardée après un retour en arrière : la version {rel.Tag} "
                 + "s'installera avec le bouton d'installation.");
            return false;
        }
        _log($"Mise à jour du mod : {o.Settings.InstalledVersion} → {rel.Tag}");
        o.Release = rel;
        await InstallAsync(o);
        return true;
    }

    /// <summary>
    /// Capture d'ecran du depot public (docs/evidence, deja publiee dans le README), telechargee une
    /// fois puis gardee dans le cache. ref = etiquette de release (ou "main"). null si indisponible.
    /// </summary>
    public static async Task<string> CachedRepoImageAsync(string file, string gitRef)
    {
        var dest = Path.Combine(Work, "cache", "captures", file);
        if (File.Exists(dest))
            return dest;
        try
        {
            var url = $"https://raw.githubusercontent.com/{Repo}/{Uri.EscapeDataString(gitRef)}/docs/evidence/{Uri.EscapeDataString(file)}";
            var data = await Http.GetByteArrayAsync(url);
            Directory.CreateDirectory(Path.GetDirectoryName(dest)!);
            await File.WriteAllBytesAsync(dest, data);
            return dest;
        }
        catch (Exception)
        {
            return null; // hors ligne : le carrousel reste vide
        }
    }

    async Task DownloadAsync(string url, string dest)
    {
        _log($"Téléchargement : {url}");
        Directory.CreateDirectory(Path.GetDirectoryName(dest)!);
        using var resp = await Http.GetAsync(url, HttpCompletionOption.ResponseHeadersRead);
        resp.EnsureSuccessStatusCode();
        var tmp = dest + ".part";
        await using (var fs = File.Create(tmp))
            await resp.Content.CopyToAsync(fs);
        File.Move(tmp, dest, true);
    }

    /// <summary>Remplace l'executable du launcher par la version de la release, puis le relance.</summary>
    public async Task<bool> SelfUpdateAsync(Release rel)
    {
        if (rel == null || string.IsNullOrEmpty(rel.LauncherUrl) || (rel.LauncherVersion ?? rel.Version) <= LauncherVersion)
            return false;
        var exe = Environment.ProcessPath;
        if (string.IsNullOrEmpty(exe))
            return false;
        var fresh = exe + ".new";
        await DownloadAsync(rel.LauncherUrl, fresh);
        // Garde-fou : on ne remplace que par un executable plus recent (evite une boucle de relances).
        if (Version.TryParse(FileVersionInfo.GetVersionInfo(fresh).FileVersion, out var got) && got <= LauncherVersion)
        {
            _log($"Launcher : la version jointe ({got}) n'est pas plus récente, rien à remplacer.");
            File.Delete(fresh);
            return false;
        }
        _log($"Launcher : mise à jour vers {got?.ToString() ?? (rel.LauncherVersion ?? rel.Version).ToString()}, redémarrage.");
        var old = exe + ".old";
        if (File.Exists(old))
            File.Delete(old);
        File.Move(exe, old);   // Windows permet de renommer un executable en cours d'execution
        File.Move(fresh, exe);
        Process.Start(new ProcessStartInfo(exe) { UseShellExecute = true });
        return true;
    }

    // ---- Installation ----

    public sealed class Options
    {
        public Settings Settings;
        /// <summary>Dossier de donnees de Ryujinx impose (essais) ; sinon detecte.</summary>
        public string DataDirOverride;
        /// <summary>Archive du mod locale (essais, ou hors ligne) ; sinon telechargee.</summary>
        public string LocalModZip;
        public Release Release;
    }

    public async Task InstallAsync(Options o)
    {
        var s = o.Settings;
        _progress(0);
        CheckInputs(s);
        var dataDir = s.RyujinxDataDir(o.DataDirOverride);
        var keys = KeysFile(dataDir);
        if (!File.Exists(keys))
            throw new InvalidOperationException($"Clés introuvables : {keys}. Lancez une fois l'émulateur avec vos clés installées.");

        // 1. Archive du mod
        string zip, version;
        if (!string.IsNullOrEmpty(o.LocalModZip))
        {
            zip = o.LocalModZip;
            version = "local";
        }
        else
        {
            var rel = o.Release ?? await GetLatestReleaseAsync();
            if (rel == null || string.IsNullOrEmpty(rel.ModZipUrl))
                throw new InvalidOperationException("Aucune version du mod n'est encore publiée.");
            zip = Path.Combine(Work, "downloads", $"botw-coop-mod-{rel.Tag}.zip");
            if (!File.Exists(zip))
                await DownloadAsync(rel.ModZipUrl, zip);
            version = rel.Tag;
        }
        var modDir = Path.Combine(Work, "mod");
        // Extraction a cote puis echange : une archive abimee laisse la version installee intacte.
        var fresh = modDir + ".new";
        if (Directory.Exists(fresh))
            Directory.Delete(fresh, true);
        ZipFile.ExtractToDirectory(zip, fresh);
        if (!File.Exists(Path.Combine(fresh, "subsdk9")))
        {
            Directory.Delete(fresh, true);
            throw new InvalidOperationException("Archive du mod incomplète (subsdk9 absent).");
        }
        if (Directory.Exists(modDir))
            Directory.Delete(modDir, true);
        Directory.Move(fresh, modDir);
        var modVersion = File.Exists(Path.Combine(modDir, "VERSION")) ? File.ReadAllText(Path.Combine(modDir, "VERSION")).Trim() : version;
        RememberInstalledZip(s, zip, modVersion);
        _log($"Mod : version {modVersion}");
        _progress(10);

        // 2. Fichiers generes depuis le jeu de l'utilisateur (une fois par version et par copie du jeu)
        var generated = Path.Combine(Work, "generated", "romfs");
        var scripts = Path.Combine(modDir, "scripts");
        var questAudit = Path.Combine(scripts, "audit_quest_objects.py");
        var hasQuestAudit = File.Exists(questAudit);
        var ruta = Path.Combine(scripts, "build_ruta_return.py");
        var hasRuta = File.Exists(ruta);
        var rutaScene = Path.Combine(generated, "botw-coop-ruta.sbeventpack");
        var questLocal = Path.Combine(Work, "generated", "quest-local.tsv");
        var syncFlags = Path.Combine(generated, "botw-coop", "sync-flags.bin");
        var key = GenerationKey(s, modDir);
        if (s.GeneratedKey != key || !File.Exists(Path.Combine(generated, "Actor", "ActorInfo.product.sbyml"))
            || !File.Exists(syncFlags) || (hasQuestAudit && !File.Exists(questLocal))
            || (hasRuta && !File.Exists(rutaScene)))
        {
            var python = await EnsurePythonAsync();
            if (hasRuta && !await TryRunAsync(python, "-I -c \"import evfl\""))
                await RunAsync(python, "-I -m pip install --no-warn-script-location evfl==1.3.0", "lecture de la scène de Sidon");
            _progress(30);
            var romfs = Path.Combine(Work, "romfs-1.9.0");
            ExtractRomfs(keys, s.BaseNsp, s.UpdateNsp, romfs, hasQuestAudit);
            _progress(50);
            if (Directory.Exists(Path.Combine(Work, "generated")))
                Directory.Delete(Path.Combine(Work, "generated"), true);
            Directory.CreateDirectory(Path.Combine(generated, "botw-coop"));
            var flags = Path.Combine(Work, "generated", "flags.tsv");
            await RunAsync(python, $"-I \"{Path.Combine(scripts, "gamedata_names.py")}\" \"{romfs}\" \"{flags}\"", "catalogue des drapeaux");
            var syncArgs = $"-I \"{Path.Combine(scripts, "build_sync_flags.py")}\" \"{flags}\" \"{syncFlags}\"";
            if (hasQuestAudit)
            {
                // La liste compilee dans le plugin couvre aussi le DLC, que le lanceur n'extrait pas.
                await RunAsync(python, $"-I \"{questAudit}\" \"{romfs}\" - \"{flags}\" \"{questLocal}\"", "objets de quête individuels");
                syncArgs += $" \"{questLocal}\"";
            }
            await RunAsync(python, syncArgs, "liste blanche");
            _progress(60);
            await RunAsync(python, $"-I \"{Path.Combine(scripts, "build_travel_points.py")}\" \"{romfs}\" \"{Path.Combine(generated, "botw-coop", "travel-points.txt")}\"", "points de voyage");
            await RunAsync(python, $"-I \"{Path.Combine(scripts, "build_puppet.py")}\" \"{romfs}\" \"{generated}\"", "Link du partenaire, armures, armes");
            _progress(85);
            await RunAsync(python, $"-I \"{Path.Combine(scripts, "build_item_names.py")}\" \"{romfs}\" EUfr \"{generated}\"", "noms des objets");
            if (File.Exists(Path.Combine(scripts, "build_cutscenes.py")))
                await RunAsync(python, $"-I \"{Path.Combine(scripts, "build_cutscenes.py")}\" \"{romfs}\" \"{generated}\"", "liste des cinématiques");
            if (hasRuta)
                await RunAsync(python, $"-I \"{ruta}\" \"{romfs}\" \"{generated}\"", "retour au domaine Zora");
            s.GeneratedKey = key;
        }
        else
        {
            _log("Fichiers du mod déjà générés pour cette version et ce jeu.");
        }
        _progress(90);

        // 3. Copie dans Ryujinx
        var target = ModTarget(dataDir);
        Directory.CreateDirectory(Path.Combine(target, "exefs"));
        File.Copy(Path.Combine(modDir, "subsdk9"), Path.Combine(target, "exefs", "subsdk9"), true);
        CopyTree(generated, Path.Combine(target, "romfs"));
        if (!hasRuta)
            File.Delete(Path.Combine(target, "romfs", Path.GetFileName(rutaScene)));
        WriteModConfig(target, s);
        _log($"Mod installé dans {target}");
        if (Eden.IsEdenDataDir(dataDir))
        {
            EnsureEdenUpdate(dataDir, s.UpdateNsp);
        }
        else
        {
            if (s.FixIgnoreMissingServices)
                FixRyujinxConfig(dataDir);
            EnsureUpdateSelected(dataDir, s.UpdateNsp);
        }
        s.InstalledVersion = modVersion;
        if (string.IsNullOrEmpty(o.LocalModZip))
            s.HoldVersion = false;  // installation d'une release : les mises a jour automatiques reprennent
        s.Save();
        _progress(100);
    }

    /// <summary>
    /// Garde l'archive de chaque version installee dans Work/versions (deux au plus : l'actuelle et la
    /// precedente). Les archives locales d'essai y sont copiees aussi, le fichier d'origine pouvant disparaitre.
    /// </summary>
    static void RememberInstalledZip(Settings s, string zip, string modVersion)
    {
        var dir = Path.Combine(Work, "versions");
        Directory.CreateDirectory(dir);
        var safe = string.Concat(modVersion.Select(c => char.IsLetterOrDigit(c) || c == '.' || c == '-' ? c : '_'));
        var kept = Path.Combine(dir, $"botw-coop-mod-{safe}.zip");
        if (!string.Equals(Path.GetFullPath(zip), Path.GetFullPath(kept), StringComparison.OrdinalIgnoreCase))
            File.Copy(zip, kept, true);
        if (!string.IsNullOrEmpty(s.InstalledVersion) && s.InstalledVersion != modVersion
            && !string.IsNullOrEmpty(s.InstalledModZip) && File.Exists(s.InstalledModZip))
        {
            s.PreviousVersion = s.InstalledVersion;
            s.PreviousModZip = s.InstalledModZip;
        }
        s.InstalledModZip = kept;
        foreach (var old in Directory.GetFiles(dir, "botw-coop-mod-*.zip"))
            if (!PathEquals(old, kept) && !PathEquals(old, s.PreviousModZip))
                File.Delete(old);
    }

    static bool PathEquals(string a, string b) => !string.IsNullOrEmpty(a) && !string.IsNullOrEmpty(b)
        && string.Equals(Path.GetFullPath(a), Path.GetFullPath(b), StringComparison.OrdinalIgnoreCase);

    public static bool CanRollback(Settings s) => !string.IsNullOrEmpty(s.PreviousModZip) && File.Exists(s.PreviousModZip);

    /// <summary>
    /// Reinstalle la version precedente depuis son archive gardee. Les sauvegardes ne sont pas touchees ; les deux
    /// joueurs doivent avoir la meme version (le relais refuse un protocole different).
    /// </summary>
    public async Task<string> RollbackAsync(Options o)
    {
        var s = o.Settings;
        if (!CanRollback(s))
            throw new InvalidOperationException("Aucune version précédente n'est gardée sur ce PC.");
        var target = s.PreviousVersion;
        _log($"Retour à la version {target} (actuelle : {s.InstalledVersion}).");
        o.LocalModZip = s.PreviousModZip;
        await InstallAsync(o);
        s.HoldVersion = true;
        s.Save();
        return $"Version {s.InstalledVersion} réinstallée. L'autre joueur doit utiliser la même version.";
    }

    static void CheckInputs(Settings s)
    {
        if (string.IsNullOrEmpty(s.RyujinxExe) || !File.Exists(s.RyujinxExe))
            throw new InvalidOperationException("Indiquez l'émulateur (Ryujinx.exe ou eden.exe).");
        if (!File.Exists(s.BaseNsp))
            throw new InvalidOperationException("Indiquez le jeu de base (.nsp).");
        if (!File.Exists(s.UpdateNsp))
            throw new InvalidOperationException("Indiquez la mise à jour 1.9.0 (.nsp).");
    }

    public static string ModTarget(string dataDir) => Eden.IsEdenDataDir(dataDir)
        ? Eden.ModTarget(dataDir)
        : Path.Combine(dataDir, "mods", "contents", TitleId, "botw-coop");

    /// <summary>Fichier prod.keys de l'emulateur (Ryujinx : system\, Eden : keys\).</summary>
    public static string KeysFile(string dataDir) => Eden.IsEdenDataDir(dataDir)
        ? Eden.KeysFile(dataDir)
        : Path.Combine(dataDir, "system", "prod.keys");

    /// <summary>Eden : la mise a jour 1.9.0 doit etre installee dans sa NAND (voir Eden.cs).</summary>
    void EnsureEdenUpdate(string dataDir, string updateNsp)
    {
        var n = Eden.InstallNsp(updateNsp, dataDir, _log);
        _log(n > 0 ? $"Eden : mise à jour 1.9.0 installée ({n} fichiers)." : "Eden : mise à jour 1.9.0 déjà installée.");
    }

    static string GenerationKey(Settings s, string modDir)
    {
        var sb = new StringBuilder();
        foreach (var f in new[] { s.BaseNsp, s.UpdateNsp })
            sb.Append(Path.GetFileName(f)).Append('|').Append(new FileInfo(f).Length).Append('|');
        foreach (var f in Directory.GetFiles(Path.Combine(modDir, "scripts")).OrderBy(x => x, StringComparer.Ordinal))
            sb.Append(Convert.ToHexString(SHA256.HashData(File.ReadAllBytes(f)))).Append('|');
        return Convert.ToHexString(SHA256.HashData(Encoding.UTF8.GetBytes(sb.ToString())));
    }

    internal static void CopyTree(string src, string dst, Func<string, bool> skipDirectory = null)
    {
        Directory.CreateDirectory(dst);
        foreach (var file in Directory.EnumerateFiles(src))
            File.Copy(file, Path.Combine(dst, Path.GetFileName(file)), true);
        foreach (var dir in Directory.EnumerateDirectories(src))
            if (skipDirectory?.Invoke(dir) != true)
                CopyTree(dir, Path.Combine(dst, Path.GetFileName(dir)), skipDirectory);
    }

    internal static void CopyInitialPlayer2Saves(string src, string dst) => CopyTree(src, dst, dir =>
        string.Equals(Path.GetFileName(dir), "coop", StringComparison.OrdinalIgnoreCase) &&
        (File.Exists(Path.Combine(dir, "seeded")) || File.Exists(Path.Combine(dir, "profile.id")) ||
            string.Equals(Path.GetFileName(Path.GetDirectoryName(dir)), "01007EF00011E000", StringComparison.OrdinalIgnoreCase)));

    void WriteModConfig(string target, Settings s)
    {
        var lines = new List<string>();
        var relay = RelayFor(s);
        if (!string.IsNullOrEmpty(relay))
            lines.Add($"relay={relay}");
        if (!string.IsNullOrEmpty(s.Password))
            lines.Add($"password={s.Password}");
        var cfg = Path.Combine(target, "romfs", "botw-coop.txt");
        Directory.CreateDirectory(Path.GetDirectoryName(cfg)!);
        File.WriteAllLines(cfg, lines, new UTF8Encoding(false));
        _log($"Relais : {(string.IsNullOrEmpty(relay) ? "127.0.0.1:47800" : relay)}, mot de passe : {(string.IsNullOrEmpty(s.Password) ? "non" : "oui")}");
    }

    /// <summary>Hote : son propre relais sur son adresse de reseau local ; invite : l'adresse saisie.</summary>
    public static string RelayFor(Settings s)
    {
        if (s.LocalDuo)
            return "127.0.0.1:47800";
        if (s.Host)
        {
            var ip = LanAddress();
            return ip == null ? "" : $"{ip}:47800";
        }
        var a = (s.RelayAddress ?? "").Trim();
        if (a.Length > 0 && !a.Contains(':'))
            a += ":47800";
        return a;
    }

    /// <summary>
    /// Test de connexion au relais : connexion TCP (3 s au plus), lecture de la premiere ligne
    /// (HELLO &lt;id&gt; &lt;version du protocole&gt; &lt;defi&gt;), puis fermeture sans rien envoyer : le relais
    /// note juste une connexion et un depart. Renvoie un message pour l'utilisateur.
    /// </summary>
    public static async Task<(bool Ok, string Message)> TestRelayAsync(string address)
    {
        var a = (address ?? "").Trim();
        if (a.Length == 0)
            return (false, "Indiquez l'adresse de l'hôte.");
        var host = a;
        var port = 47800;
        var colon = a.LastIndexOf(':');
        if (colon > 0 && int.TryParse(a[(colon + 1)..], out var p))
        {
            host = a[..colon];
            port = p;
        }
        try
        {
            using var client = new TcpClient();
            using var cts = new CancellationTokenSource(TimeSpan.FromSeconds(3));
            await client.ConnectAsync(host, port, cts.Token);
            client.ReceiveTimeout = 3000;
            using var reader = new StreamReader(client.GetStream(), Encoding.ASCII);
            var hello = await reader.ReadLineAsync(cts.Token) ?? "";
            var parts = hello.Split(' ', StringSplitOptions.RemoveEmptyEntries);
            if (parts.Length >= 3 && parts[0] == "HELLO")
                return (true, $"Serveur de la partie joignable ({host}:{port}, protocole v{parts[2]}).");
            return (false, $"{host}:{port} répond, mais ce n'est pas le serveur de BOTW Coop.");
        }
        catch (OperationCanceledException)
        {
            return (false, $"Pas de réponse de {host}:{port} en 3 s. Vérifiez l'adresse, que l'hôte a cliqué sur « Jouer », " +
                           "et que le pare-feu Windows de l'hôte autorise Python (réseau privé).");
        }
        catch (SocketException e) when (e.SocketErrorCode == SocketError.ConnectionRefused)
        {
            return (false, $"{host} refuse la connexion : le serveur n'est pas lancé. L'hôte doit cliquer sur « Jouer ».");
        }
        catch (Exception e)
        {
            return (false, $"Connexion à {host}:{port} impossible : {e.Message}");
        }
    }

    /// <summary>
    /// Adresse IPv4 privee du reseau local (VPN exclus). Les cartes physiques (Wi-Fi, Ethernet) passent
    /// d'abord : constate le 2026-11-16 chez l'utilisateur, un VPN commercial (CyberGhost, WireGuard) avait
    /// une adresse 10.x et etait choisi a la place du Wi-Fi 192.168.x, injoignable pour un joueur du reseau local.
    /// </summary>
    public static string LanAddress() => PrivateAddress(physicalOnly: true) ?? PrivateAddress(physicalOnly: false);

    static bool IsPhysicalNic(NetworkInterface nic)
    {
        var d = (nic.Name + " " + nic.Description).ToLowerInvariant();
        foreach (var word in new[] { "vpn", "wireguard", "tap-windows", "tunnel", "virtual", "hyper-v", "vmware", "virtualbox", "cyberghost", "openvpn", "wintun" })
            if (d.Contains(word))
                return false;
        return nic.NetworkInterfaceType is NetworkInterfaceType.Ethernet or NetworkInterfaceType.Wireless80211
            or NetworkInterfaceType.GigabitEthernet or NetworkInterfaceType.FastEthernetT or NetworkInterfaceType.FastEthernetFx;
    }

    static string PrivateAddress(bool physicalOnly)
    {
        foreach (var nic in NetworkInterface.GetAllNetworkInterfaces())
        {
            if (nic.OperationalStatus != OperationalStatus.Up || nic.NetworkInterfaceType == NetworkInterfaceType.Loopback || IsVpnNic(nic))
                continue;
            if (physicalOnly && !IsPhysicalNic(nic))
                continue;
            foreach (var u in nic.GetIPProperties().UnicastAddresses)
            {
                if (u.Address.AddressFamily != AddressFamily.InterNetwork)
                    continue;
                var b = u.Address.GetAddressBytes();
                var isPrivate = b[0] == 10 || (b[0] == 172 && b[1] >= 16 && b[1] <= 31) || (b[0] == 192 && b[1] == 168);
                if (isPrivate)
                    return u.Address.ToString();
            }
        }
        return null;
    }

    /// <summary>
    /// Interface d'un VPN prive entre joueurs : Tailscale ou ZeroTier (nom ou description de la carte
    /// reseau), ou adresse dans 100.64.0.0/10 (plage partagee utilisee par Tailscale, RFC 6598).
    /// </summary>
    static bool IsVpnNic(NetworkInterface nic)
    {
        var text = (nic.Name + " " + nic.Description).ToLowerInvariant();
        if (text.Contains("tailscale") || text.Contains("zerotier"))
            return true;
        foreach (var u in nic.GetIPProperties().UnicastAddresses)
        {
            var b = u.Address.GetAddressBytes();
            if (u.Address.AddressFamily == AddressFamily.InterNetwork && b[0] == 100 && b[1] >= 64 && b[1] <= 127)
                return true;
        }
        return false;
    }

    /// <summary>Adresse IPv4 de ce PC sur un VPN prive (Tailscale, ZeroTier), ou null.</summary>
    public static string VpnAddress()
    {
        foreach (var nic in NetworkInterface.GetAllNetworkInterfaces())
        {
            if (nic.OperationalStatus != OperationalStatus.Up || !IsVpnNic(nic))
                continue;
            foreach (var u in nic.GetIPProperties().UnicastAddresses)
                if (u.Address.AddressFamily == AddressFamily.InterNetwork)
                    return u.Address.ToString();
        }
        return null;
    }

    /// <summary>
    /// Ryujinx : « Ignorer les services manquants » doit etre active (sinon le jeu 1.9.0 s'arrete
    /// apres environ 2 minutes, README). Copie de securite de Config.json avant modification.
    /// </summary>
    void FixRyujinxConfig(string dataDir)
    {
        var cfg = Path.Combine(dataDir, "Config.json");
        if (!File.Exists(cfg))
        {
            _log("Config.json de Ryujinx absent : réglage « Ignorer les services manquants » à faire dans Ryujinx.");
            return;
        }
        var json = JsonNode.Parse(File.ReadAllText(cfg));
        if (json is not JsonObject obj)
            return;
        if (obj["ignore_missing_services"]?.GetValue<bool>() == true)
            return;
        var backup = cfg + ".avant-botw-coop";
        if (!File.Exists(backup))
            File.Copy(cfg, backup);
        obj["ignore_missing_services"] = true;
        File.WriteAllText(cfg, obj.ToJsonString(new JsonSerializerOptions { WriteIndented = true }));
        _log($"Ryujinx : « Ignorer les services manquants » activé (copie : {backup}).");
    }

    /// <summary>
    /// Ryujinx applique la mise a jour choisie dans games\&lt;titre&gt;\updates.json
    /// ({"selected": chemin, "paths": [...]}, format ecrit aussi par tools/run-live.ps1).
    /// </summary>
    void EnsureUpdateSelected(string dataDir, string updateNsp)
    {
        var file = Path.Combine(dataDir, "games", TitleId, "updates.json");
        JsonObject obj = null;
        if (File.Exists(file))
            obj = JsonNode.Parse(File.ReadAllText(file)) as JsonObject;
        obj ??= new JsonObject();
        if (string.Equals((string)obj["selected"], updateNsp, StringComparison.OrdinalIgnoreCase))
            return;
        if (File.Exists(file) && !File.Exists(file + ".avant-botw-coop"))
            File.Copy(file, file + ".avant-botw-coop");
        var paths = obj["paths"] as JsonArray ?? new JsonArray();
        if (!paths.Any(p => string.Equals((string)p, updateNsp, StringComparison.OrdinalIgnoreCase)))
            paths.Add(updateNsp);
        obj["paths"] = paths.DeepClone();
        obj["selected"] = updateNsp;
        Directory.CreateDirectory(Path.GetDirectoryName(file)!);
        File.WriteAllText(file, obj.ToJsonString(new JsonSerializerOptions { WriteIndented = true }));
        _log("Ryujinx : mise à jour 1.9.0 sélectionnée pour le jeu.");
    }

    /// <summary>Recrit la configuration de la partie (relais, mot de passe) dans le mod deja installe.</summary>
    public void ApplyPartySettings(Settings s, string dataDirOverride)
    {
        var target = ModTarget(s.RyujinxDataDir(dataDirOverride));
        if (Directory.Exists(Path.Combine(target, "romfs")))
            WriteModConfig(target, s);
    }

    public void Uninstall(Settings s, string dataDirOverride)
    {
        var target = ModTarget(s.RyujinxDataDir(dataDirOverride));
        if (Directory.Exists(target))
        {
            Directory.Delete(target, true);
            _log($"Retiré : {target}");
        }
        else
        {
            _log("Le mod n'était pas installé.");
        }
        // Mod du joueur 2 (deux joueurs sur ce PC) ; son dossier et ses sauvegardes restent.
        var p2 = ModTarget(Player2DataDirFor(s));
        if (Directory.Exists(p2))
        {
            Directory.Delete(p2, true);
            _log($"Retiré : {p2}");
        }
        s.InstalledVersion = "";
        s.Save();
    }

    // ---- Python portable ----

    async Task<string> EnsurePythonAsync()
    {
        var dir = Path.Combine(Work, "python");
        var exe = Path.Combine(dir, "python.exe");
        if (File.Exists(exe) && await TryRunAsync(exe, "-c \"import oead, rstb\""))
            return exe;
        _log("Installation de Python portable (python.org) et des paquets oead, rstb (PyPI)…");
        var zip = Path.Combine(Work, "downloads", Path.GetFileName(PythonZipUrl));
        if (!File.Exists(zip))
            await DownloadAsync(PythonZipUrl, zip);
        if (Directory.Exists(dir))
            Directory.Delete(dir, true);
        ZipFile.ExtractToDirectory(zip, dir);
        // Python portable : « import site » est commente dans pythonXY._pth ; il faut l'activer pour pip.
        foreach (var pth in Directory.GetFiles(dir, "python*._pth"))
        {
            var text = File.ReadAllText(pth).Replace("#import site", "import site");
            File.WriteAllText(pth, text);
        }
        var getPip = Path.Combine(Work, "downloads", "get-pip.py");
        await DownloadAsync(GetPipUrl, getPip);
        await RunAsync(exe, $"\"{getPip}\" --no-warn-script-location", "installation de pip");
        await RunAsync(exe, "-m pip install --no-warn-script-location " + string.Join(' ', PythonPackages), "paquets Python");
        return exe;
    }

    static async Task<bool> TryRunAsync(string exe, string args)
    {
        try
        {
            using var p = Process.Start(new ProcessStartInfo(exe, args)
            { UseShellExecute = false, CreateNoWindow = true, RedirectStandardOutput = true, RedirectStandardError = true });
            if (p == null)
                return false;
            await p.WaitForExitAsync();
            return p.ExitCode == 0;
        }
        catch (Exception)
        {
            return false;
        }
    }

    async Task RunAsync(string exe, string args, string what)
    {
        _log($"→ {what}");
        var psi = new ProcessStartInfo(exe, args)
        {
            UseShellExecute = false, CreateNoWindow = true,
            RedirectStandardOutput = true, RedirectStandardError = true,
            StandardOutputEncoding = Encoding.UTF8, StandardErrorEncoding = Encoding.UTF8,
        };
        psi.Environment["PYTHONIOENCODING"] = "utf-8";
        using var p = Process.Start(psi) ?? throw new InvalidOperationException($"{what} : impossible de lancer {exe}");
        var stdout = p.StandardOutput.ReadToEndAsync();
        var stderr = p.StandardError.ReadToEndAsync();
        await p.WaitForExitAsync();
        var outText = (await stdout).Trim();
        var errText = (await stderr).Trim();
        foreach (var line in outText.Split('\n').TakeLast(4))
            if (line.Trim().Length > 0)
                _log("   " + line.TrimEnd());
        if (p.ExitCode != 0)
        {
            foreach (var line in errText.Split('\n').TakeLast(8))
                _log("   " + line.TrimEnd());
            throw new InvalidOperationException($"{what} : échec (code {p.ExitCode})");
        }
    }

    // ---- Lecture des fichiers du jeu (meme methode que tools/romfs-extract) ----

    void ExtractRomfs(string keysPath, string baseNsp, string updateNsp, string outDir, bool hasQuestAudit)
    {
        _log("Lecture des fichiers nécessaires dans votre jeu (lecture seule)…");
        var keys = new KeySet();
        ExternalKeyReader.ReadKeyFile(keys, keysPath, null, null, null, null);
        using var baseFile = new LocalStorage(baseNsp, FileAccess.Read, FileMode.Open);
        using var updFile = new LocalStorage(updateNsp, FileAccess.Read, FileMode.Open);
        var program = ProgramNca(baseFile, keys, baseNsp);
        var update = ProgramNca(updFile, keys, updateNsp);
        var romfs = new RomFsFileSystem(program.OpenStorageWithPatch(update, NcaSectionType.Data, IntegrityCheckLevel.None));
        int count = 0;
        long total = 0;
        var prefixes = hasQuestAudit ? RomfsPrefixes.Concat(QuestAuditPrefixes).ToArray() : RomfsPrefixes;
        foreach (DirectoryEntryEx e in romfs.EnumerateEntries("/", "*", SearchOptions.RecurseSubdirectories))
        {
            if (e.Type != DirectoryEntryType.File || !prefixes.Any(p => e.FullPath.StartsWith(p, StringComparison.Ordinal)))
                continue;
            var dest = Path.Combine(outDir, e.FullPath.TrimStart('/').Replace('/', Path.DirectorySeparatorChar));
            Directory.CreateDirectory(Path.GetDirectoryName(dest)!);
            using var file = new UniqueRef<IFile>();
            romfs.OpenFile(ref file.Ref, e.FullPath.ToU8Span(), OpenMode.Read).ThrowIfFailure();
            using var output = File.Create(dest);
            var buffer = new byte[1 << 22];
            long at = 0;
            while (at < e.Size)
            {
                file.Get.Read(out long got, at, buffer.AsSpan(0, (int)Math.Min(buffer.Length, e.Size - at))).ThrowIfFailure();
                if (got <= 0)
                    throw new IOException($"{e.FullPath} : lecture arrêtée à {at} sur {e.Size}");
                output.Write(buffer, 0, (int)got);
                at += got;
            }
            count++;
            total += e.Size;
        }
        if (count == 0)
            throw new InvalidOperationException("Aucun fichier lu dans le jeu : vérifiez qu'il s'agit bien de BOTW et de sa mise à jour 1.9.0.");
        _log($"   {count} fichiers lus ({total / (1024 * 1024)} Mo)");
    }

    /// <summary>
    /// Icone du jeu (JPEG du contenu « Control » du .nsp de l'utilisateur : fichiers icon_*.dat),
    /// pour l'affichage du launcher. Gardee dans le dossier de travail ; rien n'est distribue.
    /// Renvoie le chemin du JPEG, ou null.
    /// </summary>
    public static string EnsureGameIcon(string keysPath, string nsp)
    {
        var dest = Path.Combine(Work, "cache", "game-icon.jpg");
        if (File.Exists(dest))
            return dest;
        if (!File.Exists(keysPath) || !File.Exists(nsp))
            return null;
        var keys = new KeySet();
        ExternalKeyReader.ReadKeyFile(keys, keysPath, null, null, null, null);
        using var file = new LocalStorage(nsp, FileAccess.Read, FileMode.Open);
        var control = ContentNca(file, keys, nsp, NcaContentType.Control);
        using var fs = control.OpenFileSystem(NcaSectionType.Data, IntegrityCheckLevel.None);
        string best = null;
        foreach (DirectoryEntryEx e in fs.EnumerateEntries("/", "icon_*.dat"))
        {
            // Francais de preference, sinon la premiere langue trouvee.
            if (best == null || e.Name.Contains("French", StringComparison.OrdinalIgnoreCase))
                best = e.FullPath;
        }
        if (best == null)
            return null;
        using var f = new UniqueRef<IFile>();
        fs.OpenFile(ref f.Ref, best.ToU8Span(), OpenMode.Read).ThrowIfFailure();
        f.Get.GetSize(out long size).ThrowIfFailure();
        var data = new byte[size];
        f.Get.Read(out long got, 0, data).ThrowIfFailure();
        Directory.CreateDirectory(Path.GetDirectoryName(dest)!);
        File.WriteAllBytes(dest, data.AsSpan(0, (int)got).ToArray());
        return dest;
    }

    static Nca ProgramNca(IStorage nspStorage, KeySet keys, string name) =>
        ContentNca(nspStorage, keys, name, NcaContentType.Program);

    static Nca ContentNca(IStorage nspStorage, KeySet keys, string name, NcaContentType type)
    {
        var pfs = new PartitionFileSystem();
        pfs.Initialize(nspStorage).ThrowIfFailure();
        foreach (DirectoryEntryEx t in pfs.EnumerateEntries("/", "*.tik"))
        {
            using var tik = new UniqueRef<IFile>();
            if (pfs.OpenFile(ref tik.Ref, t.FullPath.ToU8Span(), OpenMode.Read).IsFailure())
                continue;
            var ticket = new Ticket(tik.Get.AsStream());
            var titleKey = ticket.GetTitleKey(keys);
            if (titleKey != null)
                keys.ExternalKeySet.Add(new RightsId(ticket.RightsId), new AccessKey(titleKey));
        }
        foreach (DirectoryEntryEx e in pfs.EnumerateEntries("/", "*.nca"))
        {
            var f = new UniqueRef<IFile>();
            pfs.OpenFile(ref f.Ref, e.FullPath.ToU8Span(), OpenMode.Read).ThrowIfFailure();
            var nca = new Nca(keys, f.Release().AsStorage());
            if (nca.Header.ContentType == type)
                return nca;
        }
        throw new InvalidOperationException($"Pas de programme dans {Path.GetFileName(name)} (un fichier .nsp de BOTW est attendu).");
    }

    // ---- Lancement ----

    /// <summary>
    /// Sauvegarde de la partie coop, tenue par le relais de l'hote (--state) : progression partagee
    /// (drapeaux de la liste blanche), heure et jour de la session. Elle survit a la fermeture du relais ;
    /// chaque jeu y renvoie aussi sa propre progression en entrant en jeu (fusion, rien n'est retire).
    /// </summary>
    public static string CoopSavePath => Path.Combine(Work, "parties", "partie-coop.json");

    /// <summary>Journal des transferts d'objets (relay.py --ledger, tools/coop_ledger.py), propre a la partie.</summary>
    public static string CoopLedgerPath => Path.Combine(Work, "parties", "partie-coop.transferts.sqlite3");

    public sealed class CoopSaveInfo
    {
        public int Progress;     // drapeaux partages definitifs
        public int MoonFlags;    // ennemis vaincus / objets pris depuis la derniere lune de sang
        public DateTime Saved;
        public bool Exists;
    }

    /// <summary>Lecture de la sauvegarde de partie coop (format ecrit par relay.py, save_state).</summary>
    public static CoopSaveInfo ReadCoopSave()
    {
        var info = new CoopSaveInfo();
        var path = CoopSavePath;
        if (!File.Exists(path))
            return info;
        try
        {
            var json = JsonNode.Parse(File.ReadAllText(path));
            info.Progress = json?["flags"]?.AsArray().Count ?? 0;
            info.MoonFlags = json?["moon_flags"]?.AsArray().Count ?? 0;
            info.Saved = File.GetLastWriteTime(path);
            info.Exists = true;
        }
        catch (Exception)
        {
            // Fichier en cours d'ecriture ou abime : on l'affiche comme absent.
        }
        return info;
    }

    public Process StartRelay(Settings s, string modDirOverride = null)
    {
        var python = Path.Combine(Work, "python", "python.exe");
        var relay = Path.Combine(modDirOverride ?? Path.Combine(Work, "mod"), "scripts", "relay.py");
        if (!File.Exists(python) || !File.Exists(relay))
            throw new InvalidOperationException("Installez d'abord le mod (Python et le relais manquent).");
        var ip = s.LocalDuo ? "127.0.0.1" : LanAddress() ?? "127.0.0.1";
        // Par internet (choix de l'utilisateur) : ecoute aussi sur l'adresse du VPN prive, jamais sur
        // toutes les interfaces ni sur une adresse publique.
        var vpn = s.UseVpn && !s.LocalDuo ? VpnAddress() : null;
        var hosts = vpn == null ? ip : $"{ip},{vpn}";
        Directory.CreateDirectory(Path.GetDirectoryName(CoopSavePath)!);
        var args = $"-I \"{relay}\" --host {hosts} --state \"{CoopSavePath}\" --log \"{Path.Combine(Work, "relais.log")}\"";
        // Journal SQLite des transferts d'objets, a cote de la partie coop (relais plus ancien : absent).
        if (File.Exists(Path.Combine(Path.GetDirectoryName(relay)!, "coop_ledger.py")))
            args += $" --ledger \"{CoopLedgerPath}\"";
        if (!string.IsNullOrEmpty(s.Password))
            args += $" --password \"{s.Password}\"";
        var save = ReadCoopSave();
        _log(s.LocalDuo
            ? $"Relais lancé sur {ip}:47800 pour les deux fenêtres de ce PC."
            : $"Relais lancé sur {ip}:47800 (réseau local). Donnez cette adresse à l'autre joueur s'il est chez vous.");
        if (vpn != null)
            _log($"Par internet : relais aussi sur {vpn}:47800 (VPN). Donnez cette adresse à l'autre joueur s'il joue de chez lui.");
        else if (s.UseVpn && !s.LocalDuo)
            _log("Par internet : aucun VPN (Tailscale, ZeroTier) actif sur ce PC, seul le réseau local est ouvert.");
        _log(save.Exists
            ? $"Partie coop reprise : {save.Progress} éléments de progression partagés ({CoopSavePath})."
            : $"Nouvelle partie coop : elle sera gardée dans {CoopSavePath}.");
        var startInfo = new ProcessStartInfo(python, args)
        {
            UseShellExecute = false,
            CreateNoWindow = true,
            RedirectStandardInput = true,
            StandardInputEncoding = Encoding.ASCII,
        };
        // Les anciens relais ignorent cette variable et peuvent encore démarrer.
        startInfo.Environment["BOTW_COOP_SHUTDOWN_STDIN"] = "1";
        return Process.Start(startInfo);
    }

    public static bool StopRelay(Process relay)
    {
        if (relay.HasExited)
            return relay.ExitCode == 0;

        try
        {
            relay.StandardInput.WriteLine("SHUTDOWN");
            relay.StandardInput.Flush();
        }
        catch (IOException)
        {
            // Le relais peut avoir fermé le tube entre HasExited et l’écriture.
        }
        if (relay.WaitForExit(3000))
            return relay.ExitCode == 0;

        // Compatibilité avec un relais ancien ou bloqué.
        try { relay.Kill(); }
        catch (InvalidOperationException) when (relay.HasExited) { }
        relay.WaitForExit(1000);
        return false;
    }

    /// <summary>
    /// Lance Ryujinx sur le jeu. rootDataDir : dossier de donnees a part (joueur 2 sur le meme PC,
    /// essais) via l'option --root-data-dir de Ryujinx ; null = dossier habituel de l'utilisateur.
    /// </summary>
    public Process StartGame(Settings s, string rootDataDir = null, string who = null)
    {
        if (Eden.IsEdenExe(s.RyujinxExe))
        {
            // Eden : le joueur 2 sur ce PC a sa propre copie d'Eden (rootDataDir = son dossier de donnees).
            var exe = rootDataDir != null && Path.GetFullPath(rootDataDir) == Path.GetFullPath(Eden.Player2DataDir) ? Eden.Player2Exe : s.RyujinxExe;
            _log(who == null ? "Lancement d'Eden…" : $"Lancement d'Eden ({who})…");
            var edenData = Eden.DataDir(exe);
            if (s.EdenImmediatePresent)
                Eden.ApplyImmediatePresent(edenData, _log);
            else
                Eden.RestorePresent(edenData, _log);  // option retiree depuis un arret brutal
            var startInfo = new ProcessStartInfo(exe, $"-g \"{s.BaseNsp}\"")
            {
                UseShellExecute = false, WorkingDirectory = Path.GetDirectoryName(exe),
            };
            void RestorePresent()
            {
                try { Eden.RestorePresent(edenData, _log); }
                catch (Exception e) { _log("Réglage de présentation non remis : " + e.Message); }
            }
            return StartLoggedGame(startInfo, s, edenData, who, "eden", s.EdenImmediatePresent ? RestorePresent : null);
        }
        _log(who == null ? "Lancement de Ryujinx…" : $"Lancement de Ryujinx ({who})…");
        // Chemin complet : Ryujinx part de son propre dossier, et un chemin relatif introuvable le fait
        // retomber sur le dossier habituel de l'utilisateur (constate a l'essai du 2026-11-15).
        var args = rootDataDir == null ? $"\"{s.BaseNsp}\"" : $"--root-data-dir \"{Path.GetFullPath(rootDataDir)}\" \"{s.BaseNsp}\"";
        var ryujinx = new ProcessStartInfo(s.RyujinxExe, args)
        {
            UseShellExecute = false, WorkingDirectory = Path.GetDirectoryName(s.RyujinxExe),
        };
        return StartLoggedGame(ryujinx, s, s.RyujinxDataDir(rootDataDir), who, "ryujinx");
    }

    Process StartLoggedGame(ProcessStartInfo startInfo, Settings s, string dataDir, string who, string name, Action onExit = null)
    {
        // Eden attend des descripteurs de sortie valides même depuis le lanceur WinForms sans console.
        startInfo.RedirectStandardOutput = true;
        startInfo.RedirectStandardError = true;
        var logName = who == null || who == "joueur 1" ? $"{name}.log" : $"{name}-{who.Replace(' ', '-')}.log";
        var writer = new StreamWriter(new FileStream(Path.Combine(Work, logName), FileMode.Create, FileAccess.Write, FileShare.ReadWrite),
            new UTF8Encoding(false)) { AutoFlush = true };
        var p = new Process { StartInfo = startInfo, EnableRaisingEvents = true };
        var gate = new object();
        int streams = 2;
        void Write(string line)
        {
            lock (gate)
            {
                if (streams == 0)
                    return;
                if (line != null)
                    writer.WriteLine(line);
                else if (--streams == 0)
                    writer.Dispose();
            }
        }
        p.OutputDataReceived += (_, e) => Write(e.Data);
        p.ErrorDataReceived += (_, e) => Write(e.Data);
        if (onExit != null)
            p.Exited += (_, _) => onExit();
        try
        {
            StartWithPartnerHud(p, s, dataDir, who);
            p.BeginOutputReadLine();
            p.BeginErrorReadLine();
        }
        catch
        {
            lock (gate)
            {
                streams = 0;
                writer.Dispose();
            }
            throw;
        }
        return p;
    }

    void StartWithPartnerHud(Process emulator, Settings settings, string dataDir, string who)
    {
        UdpClient receiver = null;
        var nickname = (who == "joueur 2" ? settings.SecondPlayerNickname : settings.PlayerNickname)?.Trim();
        bool enableHud = settings.EdenPartnerHud && System.Windows.Forms.Application.MessageLoop;
        bool sendName = nickname?.Length is > 0 and <= 24 && !nickname.Any(char.IsControl);
        var config = Path.Combine(ModTarget(dataDir), "romfs", "botw-coop.txt");
        // Toujours réécrit : un pseudonyme effacé ou un panneau désactivé ne doit pas laisser l'ancienne ligne.
        if (File.Exists(config))
        {
            try
            {
                var lines = File.ReadAllLines(config).Where(line =>
                    !line.StartsWith("desktop_hud_port=", StringComparison.Ordinal)
                    && !line.StartsWith("nickname_hex=", StringComparison.Ordinal)
                    && !line.StartsWith("dialogue=", StringComparison.Ordinal)).ToList();
                lines.Add($"dialogue={Math.Clamp(settings.DialogueMode, 0, 2)}");
                if (enableHud)
                {
                    receiver = new UdpClient(new IPEndPoint(IPAddress.Loopback, 0));
                    lines.Add($"desktop_hud_port={((IPEndPoint)receiver.Client.LocalEndPoint).Port}");
                }
                if (sendName)
                    lines.Add("nickname_hex=" + Convert.ToHexString(Encoding.UTF8.GetBytes(nickname)));
                File.WriteAllLines(config, lines);
            }
            catch (Exception e) when (e is SocketException or IOException or UnauthorizedAccessException)
            {
                receiver?.Dispose();
                receiver = null;
                _log("Panneau partenaire : " + e.Message);
            }
        }
        try { emulator.Start(); }
        catch { receiver?.Dispose(); throw; }
        if (receiver == null)
            return;
        try
        {
            var alias = who == "joueur 2" ? settings.PartnerHudSecondName : settings.PartnerHudName;
            new PartnerHud(emulator.Id, receiver, alias ?? "", settings).Start();
        }
        catch (ArgumentException) { receiver.Dispose(); }
    }

    // ---- Journaux a envoyer ----

    /// <summary>
    /// Regroupe les journaux de la derniere partie dans une archive sur le Bureau : fenetres de jeu
    /// (Ryujinx et mod), relais, installation, plus un resume (versions, mode). Le mot de passe de la
    /// partie n'y figure pas. Renvoie le chemin de l'archive.
    /// </summary>
    public static string PackLogs(Settings s, string destDir = null)
    {
        var desktop = destDir ?? Environment.GetFolderPath(Environment.SpecialFolder.DesktopDirectory);
        var dest = Path.Combine(desktop, $"BotwCoop-journaux-{DateTime.Now:yyyy-MM-dd_HH-mm}.zip");
        using var zip = ZipFile.Open(dest, ZipArchiveMode.Create);
        foreach (var name in Directory.GetFiles(Work, "*.log"))
        {
            // Lecture partagee : le jeu et le relais peuvent encore ecrire dans ces fichiers.
            using var src = new FileStream(name, FileMode.Open, FileAccess.Read, FileShare.ReadWrite | FileShare.Delete);
            using var dst = zip.CreateEntry(Path.GetFileName(name), CompressionLevel.Optimal).Open();
            src.CopyTo(dst);
        }
        // Eden ecrit son journal (et celui du mod) dans son propre dossier.
        if (Eden.IsEdenExe(s.RyujinxExe))
        {
            foreach (var (log, label) in new[] { (Eden.LogFile(Eden.DataDir(s.RyujinxExe)), "eden.log"), (Eden.LogFile(Eden.Player2DataDir), "eden-joueur-2.log") })
            {
                if (!File.Exists(log))
                    continue;
                using var src = new FileStream(log, FileMode.Open, FileAccess.Read, FileShare.ReadWrite | FileShare.Delete);
                using var dst = zip.CreateEntry(label, CompressionLevel.Optimal).Open();
                src.CopyTo(dst);
            }
        }
        var info = new StringBuilder();
        info.AppendLine($"launcher {LauncherVersion.ToString(3)}");
        info.AppendLine($"mod {s.InstalledVersion}");
        info.AppendLine($"emulateur {(Eden.IsEdenExe(s.RyujinxExe) ? "Eden" : "Ryujinx")}");
        info.AppendLine($"mode {(s.LocalDuo ? "deux sur ce PC" : s.Host ? "hote" : "invite")}");
        info.AppendLine($"relais {RelayFor(s)}");
        info.AppendLine($"mot de passe {(string.IsNullOrEmpty(s.Password) ? "non" : "oui (non copie)")}");
        info.AppendLine($"Windows {Environment.OSVersion.Version}");
        var entry = zip.CreateEntry("infos.txt");
        using (var w = new StreamWriter(entry.Open(), new UTF8Encoding(false)))
            w.Write(info.ToString());
        return dest;
    }

    // ---- Deux joueurs sur le meme PC ----

    /// <summary>
    /// Deux fenetres sur ce PC : prepare le joueur 2, lance le joueur 1 (dossier habituel), puis le
    /// joueur 2 (son dossier) quelques secondes plus tard, pour que le joueur 1 se connecte en premier.
    /// Le relais (hote) doit deja tourner.
    /// </summary>
    public async Task<Process[]> StartLocalDuoAsync(Settings s, string dataDirOverride)
    {
        await Task.Run(() => PreparePlayer2(s, dataDirOverride));
        var p1 = StartGame(s, dataDirOverride, "joueur 1");
        await Task.Delay(8000);
        var p2 = StartGame(s, Player2DataDirFor(s), "joueur 2");
        _log("Deux fenêtres lancées : une manette par joueur.");
        return new[] { p1, p2 };
    }

    /// <summary>Dossier de donnees Ryujinx du joueur 2 (deux fenetres sur ce PC).</summary>
    public static string Player2DataDir => Path.Combine(Work, "joueur2");

    /// <summary>Dossier de donnees du joueur 2 selon l'emulateur (Eden : sa propre copie d'Eden).</summary>
    public static string Player2DataDirFor(Settings s) => Eden.IsEdenExe(s.RyujinxExe) ? Eden.Player2DataDir : Player2DataDir;

    /// <summary>
    /// Prepare le dossier de donnees du joueur 2 a partir de celui du joueur 1 (lu seulement) :
    /// cles (system), configuration de Ryujinx, liste des mises a jour du jeu ; micrologiciel
    /// (bis\system\Contents) par jonction, sans copie ; comptes et sauvegardes copies la premiere
    /// fois si demande (sinon le joueur 2 commence une nouvelle partie). Puis copie le mod installe
    /// chez le joueur 1 (meme version, meme configuration de partie).
    /// </summary>
    public void PreparePlayer2(Settings s, string dataDirOverride)
    {
        var p1 = s.RyujinxDataDir(dataDirOverride);
        var eden = Eden.IsEdenDataDir(p1);
        var p2 = eden ? Eden.Player2DataDir : Player2DataDir;
        var keys = KeysFile(p1);
        if (!File.Exists(keys))
            throw new InvalidOperationException($"Clés introuvables : {keys}.");
        var firstTime = !Directory.Exists(Path.Combine(p2, "system"));
        Directory.CreateDirectory(p2);
        if (eden)
        {
            Eden.PreparePlayer2(s.RyujinxExe, s.Player2CopiesSave, _log);
            EnsureEdenUpdate(p2, s.UpdateNsp);
        }
        else if (firstTime)
        {
            _log($"Joueur 2 : préparation de son dossier Ryujinx ({p2})…");
            CopyTree(Path.Combine(p1, "system"), Path.Combine(p2, "system"));
            if (File.Exists(Path.Combine(p1, "Config.json")))
                File.Copy(Path.Combine(p1, "Config.json"), Path.Combine(p2, "Config.json"), true);
            // Micrologiciel : jonction (pas de droits administrateur necessaires), pas de copie.
            var firmware = Path.Combine(p1, "bis", "system", "Contents");
            var link = Path.Combine(p2, "bis", "system", "Contents");
            if (Directory.Exists(firmware) && !Directory.Exists(link))
            {
                Directory.CreateDirectory(Path.GetDirectoryName(link)!);
                using var mk = Process.Start(new ProcessStartInfo("cmd.exe", $"/c mklink /J \"{link}\" \"{firmware}\"")
                { UseShellExecute = false, CreateNoWindow = true, RedirectStandardOutput = true });
                mk?.WaitForExit(10000);
                if (!Directory.Exists(link))
                    throw new InvalidOperationException("Joueur 2 : lien vers le micrologiciel de Ryujinx impossible.");
            }
            // Comptes (bis\system\save) toujours ; parties (bis\user\save) si demande.
            var sysSave = Path.Combine(p1, "bis", "system", "save");
            if (Directory.Exists(sysSave))
                CopyTree(sysSave, Path.Combine(p2, "bis", "system", "save"));
            var userSave = Path.Combine(p1, "bis", "user", "save");
            if (s.Player2CopiesSave && Directory.Exists(userSave))
            {
                CopyInitialPlayer2Saves(userSave, Path.Combine(p2, "bis", "user", "save"));
                _log("Joueur 2 : copie des sauvegardes solo du joueur 1 pour initialiser son profil coop.");
            }
            else
            {
                _log("Joueur 2 : nouvelle partie (pas de copie de sauvegarde).");
            }
            _log("Joueur 2 : réglez sa manette une fois dans SA fenêtre (Options > Paramètres > Entrées) ; le réglage est gardé.");
        }
        if (!eden)
        {
            if (s.FixIgnoreMissingServices)
                FixRyujinxConfig(p2);
            EnsureUpdateSelected(p2, s.UpdateNsp);
        }

        // Mod : meme contenu que chez le joueur 1, recopie seulement s'il a change.
        var from = ModTarget(p1);
        var to = ModTarget(p2);
        if (!File.Exists(Path.Combine(from, "exefs", "subsdk9")))
            throw new InvalidOperationException("Installez d'abord le mod.");
        var marker = Path.Combine(to, "copie-du-joueur1.txt");
        var stamp = $"{s.InstalledVersion}|{s.GeneratedKey}|{File.GetLastWriteTimeUtc(Path.Combine(from, "exefs", "subsdk9")).Ticks}";
        if (!File.Exists(marker) || File.ReadAllText(marker) != stamp)
        {
            _log("Joueur 2 : copie du mod…");
            if (Directory.Exists(to))
                Directory.Delete(to, true); // dossier du mod du joueur 2, cree par le launcher
            CopyTree(from, to);
            File.WriteAllText(marker, stamp);
        }
        else
        {
            // Partie (relais, mot de passe) : la meme que le joueur 1.
            var cfg = Path.Combine(from, "romfs", "botw-coop.txt");
            if (File.Exists(cfg))
                File.Copy(cfg, Path.Combine(to, "romfs", "botw-coop.txt"), true);
        }
    }
}
