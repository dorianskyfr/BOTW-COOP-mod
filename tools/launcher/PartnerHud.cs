using System.Diagnostics;
using System.Drawing.Drawing2D;
using System.Globalization;
using System.Net;
using System.Net.Sockets;
using System.Runtime.InteropServices;
using System.Text;

namespace BotwCoopLauncher;

sealed class PartnerHud : Form
{
    const string Marker = "HUD1 ";
    const int PanelWidth = 205, PanelHeight = 75;
    static readonly string[] Directions = ["N", "NE", "E", "SE", "S", "SO", "O", "NO"];
    static readonly CultureInfo French = CultureInfo.GetCultureInfo("fr-FR");
    readonly Process _game;
    readonly UdpClient _receiver;
    readonly string _alias;
    readonly System.Windows.Forms.Timer _timer = new() { Interval = 200 };
    readonly byte[] _buffer = new byte[128];
    long _lastSample;
    HudSample _sample;

    readonly record struct HudSample(int Peer, int Life, int Max, int Meters, int Direction, bool Revived);
    sealed record WindowOwner(IntPtr Handle) : IWin32Window;

    public static int Run(int pid, int port, string alias)
    {
        try
        {
            using var receiver = new UdpClient(new IPEndPoint(IPAddress.Loopback, port));
            using var hud = new PartnerHud(pid, receiver, alias);
            using var context = new ApplicationContext();
            hud.FormClosed += (_, _) => context.ExitThread();
            hud._timer.Start();
            Application.Run(context);
            return 0;
        }
        catch (ArgumentException) { return 2; }
        catch (SocketException) { return 2; }
    }

    public PartnerHud(int pid, UdpClient receiver, string alias)
    {
        _game = Process.GetProcessById(pid);
        _receiver = receiver;
        _alias = alias.Trim();
        FormBorderStyle = FormBorderStyle.None;
        StartPosition = FormStartPosition.Manual;
        ShowInTaskbar = false;
        Text = "Panneau partenaire BOTW Coop";
        DoubleBuffered = true;
        BackColor = Color.FromArgb(21, 28, 27);
        Opacity = 0.91;
        _timer.Tick += (_, _) => RefreshHud();
    }

    public void Start() => _timer.Start();

    protected override bool ShowWithoutActivation => true;

    protected override CreateParams CreateParams
    {
        get
        {
            var parameters = base.CreateParams;
            const int Transparent = 0x20, ToolWindow = 0x80, NoActivate = 0x08000000;
            parameters.ExStyle |= Transparent | ToolWindow | NoActivate;
            return parameters;
        }
    }

    protected override void Dispose(bool disposing)
    {
        if (disposing)
        {
            _timer.Dispose();
            _receiver.Dispose();
            _game.Dispose();
        }
        base.Dispose(disposing);
    }

    void RefreshHud()
    {
        if (_game.HasExited)
        {
            // Close on an invisible Form may never raise FormClosed until its handle exists.
            _ = Handle;
            Close();
            return;
        }
        var previous = _sample;
        ReadDatagrams();
        _game.Refresh();
        IntPtr window = _game.MainWindowHandle;
        if (window == IntPtr.Zero || GetForegroundWindow() != window || _lastSample == 0
            || Environment.TickCount64 - _lastSample > 1500 || !GetClientRect(window, out var client))
        {
            Hide();
            return;
        }
        var origin = new Point();
        if (!ClientToScreen(window, ref origin))
        {
            Hide();
            return;
        }
        // Fit the 16:9 image into the client and leave the right-hand HUD area clear.
        int width = Math.Min(client.Right, client.Bottom * 16 / 9);
        int height = width * 9 / 16;
        if (width < 560)
        {
            Hide();
            return;
        }
        double scale = width / 1280.0;
        var placement = new Rectangle(
            origin.X + (client.Right - width) / 2 + (int)(width * 0.52),
            origin.Y + (client.Bottom - height) / 2 + (int)(height * 0.80),
            (int)(PanelWidth * scale), (int)(PanelHeight * scale));
        if (Bounds != placement)
            Bounds = placement;
        if (!Visible)
            Show(new WindowOwner(window));
        else if (_sample != previous)
            Invalidate();
    }

    void ReadDatagrams()
    {
        try
        {
            for (int i = 0; i < 16 && _receiver.Available > 0; i++)
            {
                int count = _receiver.Client.Receive(_buffer);
                ReadSample(Encoding.ASCII.GetString(_buffer, 0, count));
            }
        }
        catch (SocketException) { _lastSample = 0; }
    }

    void ReadSample(ReadOnlySpan<char> line)
    {
        if (!line.StartsWith(Marker, StringComparison.Ordinal))
            return;
        var payload = line[Marker.Length..];
        if (payload.SequenceEqual("HIDE"))
        {
            _lastSample = 0;
            return;
        }
        Span<Range> fields = stackalloc Range[6];
        Span<int> values = stackalloc int[6];
        if (payload.Split(fields, ' ') != fields.Length)
            return;
        for (int i = 0; i < fields.Length; i++)
            if (!int.TryParse(payload[fields[i]], NumberStyles.Integer, CultureInfo.InvariantCulture, out values[i]))
                return;
        if (values[0] < 0 || values[1] < -1 || values[2] is < -1 or > 1000 || values[3] < -1
            || values[4] is < -1 or > 7 || values[5] is < 0 or > 1)
            return;
        _sample = new(values[0], values[1], values[2], values[3], values[4], values[5] == 1);
        _lastSample = Environment.TickCount64;
    }

    protected override void OnPaint(PaintEventArgs e)
    {
        base.OnPaint(e);
        var g = e.Graphics;
        g.ScaleTransform((float)Width / PanelWidth, (float)Height / PanelHeight);
        g.SmoothingMode = SmoothingMode.AntiAlias;
        g.TextRenderingHint = System.Drawing.Text.TextRenderingHint.AntiAliasGridFit;
        var online = _sample.Peer > 0;
        var accent = online ? Color.FromArgb(116, 218, 210) : Color.FromArgb(171, 170, 157);
        using var accentBrush = new SolidBrush(accent);
        using var mainText = new SolidBrush(Color.FromArgb(249, 242, 219));
        using var mutedText = new SolidBrush(Color.FromArgb(203, 202, 180));
        using var heart = new SolidBrush(Color.FromArgb(246, 145, 133));
        using var border = new Pen(Color.FromArgb(127, 114, 77));
        using var heading = new Font("Segoe UI", 11, FontStyle.Bold, GraphicsUnit.Pixel);
        using var body = new Font("Segoe UI", 15, FontStyle.Bold, GraphicsUnit.Pixel);
        using var detail = new Font("Segoe UI", 11, FontStyle.Regular, GraphicsUnit.Pixel);
        using var ellipsis = new StringFormat { Trimming = StringTrimming.EllipsisCharacter, FormatFlags = StringFormatFlags.NoWrap };

        g.DrawRectangle(border, 0, 0, PanelWidth - 1, PanelHeight - 1);
        g.FillRectangle(accentBrush, 0, 0, 3, PanelHeight);
        g.FillEllipse(accentBrush, 12, 12, 6, 6);
        string name = _alias.Length > 0 ? _alias : online ? $"Joueur {_sample.Peer}" : "Partenaire";
        g.DrawString(name, heading, mainText, new RectangleF(24, 7, 112, 16), ellipsis);
        g.DrawString(online ? "En ligne" : "Hors ligne", detail, accentBrush, 140, 7);
        string meters = _sample.Meters >= 0 ? $"{_sample.Meters} m" : "—";
        string life = _sample.Life >= 0 && _sample.Max > 0
            ? $"{Hearts(_sample.Life)} / {Hearts(_sample.Max)}" : "—";
        g.DrawString("♥", body, heart, 10, 25);
        g.DrawString(life, body, mainText, 31, 25);
        if (_sample.Direction >= 0)
        {
            DrawBearing(g, accentBrush, _sample.Direction);
            meters += " " + Directions[_sample.Direction];
        }
        g.DrawString(meters, body, mainText, 126, 25);
        string status = _sample.Revived ? "Réanimé" : _sample.Life == 0 ? "À terre" :
            online && _sample.Meters < 0 ? "Position indisponible" : "";
        g.DrawString(status, detail, _sample.Revived || _sample.Life == 0 ? heart : mutedText, 12, 52);
    }

    static string Hearts(int quarters) => (quarters / 4m).ToString("0.##", French);

    static void DrawBearing(Graphics g, Brush color, int octant)
    {
        var state = g.Save();
        g.TranslateTransform(116, 34);
        g.RotateTransform(octant * 45);
        g.FillPolygon(color, [new Point(0, -6), new Point(5, 5), new Point(0, 3), new Point(-5, 5)]);
        g.Restore(state);
    }

    [StructLayout(LayoutKind.Sequential)]
    struct Rect { public int Left, Top, Right, Bottom; }

    [DllImport("user32.dll")] static extern IntPtr GetForegroundWindow();
    [DllImport("user32.dll")] static extern bool GetClientRect(IntPtr window, out Rect rect);
    [DllImport("user32.dll")] static extern bool ClientToScreen(IntPtr window, ref Point point);
}
