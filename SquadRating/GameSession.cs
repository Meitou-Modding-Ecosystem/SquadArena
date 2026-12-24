using System.Diagnostics;
using System.Text.Json;

namespace SquadRating;

/// <summary>
/// The running Meitou the fights happen in (docs/squad-rating.md "Running fights"): started by the tool on the arena save with the control channel,
/// or an already running one with <c>--attach</c>. Between batches of fights the arena save is loaded again, so bodies don't pile up.
/// </summary>
sealed class GameSession : IDisposable
{
    /// <summary>
    /// How long a load may take (<see cref="Settings.LoadMinutes"/>).
    /// </summary>
    readonly TimeSpan _loadTimeout;

    /// <summary>
    /// The channel to the game.
    /// </summary>
    public ControlChannel Channel { get; }

    /// <summary>
    /// The arena save's name in Meitou's save folder.
    /// </summary>
    readonly string _save;

    /// <summary>
    /// The game this tool started; null when attached.
    /// </summary>
    readonly Process? _process;

    /// <summary>
    /// A session on <paramref name="channel"/>, the game already running (attached) or started as <paramref name="process"/>.
    /// </summary>
    GameSession(ControlChannel channel, Settings settings, Process? process)
    {
        Channel = channel;
        _save = settings.Save;
        _loadTimeout = TimeSpan.FromMinutes(settings.LoadMinutes);
        _process = process;
    }

    /// <summary>
    /// Starts the game on the arena save with the control channel on <see cref="Settings.ControlPort"/> (0: a free port) and waits for the world.
    /// </summary>
    public static GameSession Start(Settings settings)
    {
        string exe = settings.GameExe ?? throw new UsageException("set \"game\" in squad-rating.json (the MeitouClient executable) or pass --game");
        string saveFolder = Settings.SaveFolder(settings.Save);
        if (!Directory.Exists(saveFolder)) throw new UsageException($"no save '{settings.Save}' in {Path.GetDirectoryName(saveFolder)}");

        int port = settings.ControlPort > 0 ? settings.ControlPort : ControlChannel.FreePort();
        var channel = new ControlChannel(port);
        var start = new ProcessStartInfo(exe) { WorkingDirectory = Path.GetDirectoryName(Path.GetFullPath(exe))!, UseShellExecute = false };
        string[] args = ["--control-port", port.ToString(System.Globalization.CultureInfo.InvariantCulture), "--load", saveFolder,
            settings.Headless ? "--headless" : "--windowed"];
        foreach (string a in args)
            start.ArgumentList.Add(a);
        foreach (string a in settings.GameArgs) start.ArgumentList.Add(a);

        Console.WriteLine($"Starting {exe} on '{settings.Save}'{(settings.Headless ? " (headless)" : "")}");
        var session = new GameSession(channel, settings, Process.Start(start));
        try
        {
            session.WaitForWorld();
        }
        catch
        {
            session.Dispose();
            throw;
        }

        return session;
    }

    /// <summary>
    /// Attaches to a game already running with <c>--control-port</c> <paramref name="port"/>.
    /// </summary>
    public static GameSession Attach(Settings settings, string port)
    {
        if (!int.TryParse(port, out int number) || number is < 1 or > 65535) throw new UsageException($"--attach takes the game's control port, not '{port}'");

        var channel = new ControlChannel(number);
        if (!channel.Answers()) throw new UsageException($"no game answers on port {number}; start Meitou with --control-port {number}");
        return new GameSession(channel, settings, null);
    }

    /// <summary>
    /// Loads the arena save again and runs it at the fastest speed.
    /// </summary>
    public void Reload()
    {
        Channel.Send($"quickload {_save}", TimeSpan.FromSeconds(10));
        Thread.Sleep(2000);
        WaitForWorld();
    }

    /// <summary>
    /// Runs the game at speed 5 (a running game, so fights don't stop and start the way stepping a paused game does).
    /// </summary>
    public void Run() => Channel.Send("speed 5", TimeSpan.FromSeconds(5));

    /// <summary>
    /// The player's lead character's position (x, z), the centre the fight spots are laid out round.
    /// </summary>
    public (float X, float Z) LeadPosition()
    {
        var brief = Channel.Send("observe --brief", TimeSpan.FromSeconds(5));
        if (!brief.TryGetProperty("pos", out var pos) || pos.GetArrayLength() < 2)
            throw new UsageException("the arena save has no player character to place the fights round");

        return (pos[0].GetSingle(), pos[1].GetSingle());
    }

    /// <summary>
    /// Waits until the game shows a loaded world.
    /// </summary>
    void WaitForWorld()
    {
        var elapsed = Stopwatch.StartNew();
        while (elapsed.Elapsed < _loadTimeout)
        {
            if (_process is { HasExited: true }) throw new UsageException($"the game exited (code {_process.ExitCode}); see its log.txt");
            if (Screen() == "world") return;
            Thread.Sleep(1000);
        }

        throw new UsageException($"the game did not show the world within {_loadTimeout.TotalMinutes:0} minutes (\"loadMinutes\" in squad-rating.json)");
    }

    /// <summary>
    /// The screen the game shows, or null while it does not answer.
    /// </summary>
    string? Screen()
    {
        try
        {
            var state = Channel.Send("state", TimeSpan.FromSeconds(3));
            return state.ValueKind == JsonValueKind.Object && state.TryGetProperty("screen", out var s) ? s.GetString() : null;
        }
        catch (ChannelException)
        {
            return null;
        }
    }

    /// <summary>
    /// Quits a game this tool started and closes the connection.
    /// </summary>
    public void Dispose()
    {
        if (_process is null || _process.HasExited)
        {
            Channel.Dispose();
            return;
        }

        try
        {
            Channel.Send("quit", TimeSpan.FromSeconds(5));
        }
        catch (ChannelException)
        {
        }

        Channel.Dispose();

        // A game still loading may not take the quit; it is ours, so it is stopped rather than left running.
        if (!_process.WaitForExit(TimeSpan.FromSeconds(15))) _process.Kill();
        _process.Dispose();
    }
}
