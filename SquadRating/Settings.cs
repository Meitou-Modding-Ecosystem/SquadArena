using System.Text.Json;
using Meitou.Content;
using SquadArena;

namespace SquadRating;

/// <summary>
/// Where things are and how fights run (docs/squad-rating.md "Settings"): <c>squad-rating.json</c> in the working folder, then the command line's
/// flags over it.
/// </summary>
sealed record Settings
{
    /// <summary>
    /// The settings file, read from the working folder.
    /// </summary>
    public const string FileName = "squad-rating.json";

    /// <summary>
    /// The MeitouClient executable the tool starts.
    /// </summary>
    public string? GameExe { get; init; }

    /// <summary>
    /// The Kenshi folder; null finds it as the game does (KENSHI_PATH, meitou.local.json, Steam).
    /// </summary>
    public string? KenshiDir { get; init; }

    /// <summary>
    /// The arena save's name in Meitou's save folder.
    /// </summary>
    public string Save { get; init; } = "squad-arena";

    /// <summary>
    /// Start the game without a window.
    /// </summary>
    public bool Headless { get; init; }

    /// <summary>
    /// The control folder the started game listens on.
    /// </summary>
    public string ControlDir { get; init; } = Path.Combine(Path.GetTempPath(), "squad-rating-control");

    /// <summary>
    /// The arena's exchange folder; null: <c>&lt;Kenshi&gt;/mods/SquadArena/arena</c>.
    /// </summary>
    public string? ArenaDir { get; init; }

    /// <summary>
    /// Where fight results and the fight list are kept.
    /// </summary>
    public string RunsDir { get; init; } = "squad-rating-runs";

    /// <summary>
    /// Fights between reloads of the arena save (each at its own spot round the player).
    /// </summary>
    public int FightsPerLoad { get; init; } = 8;

    /// <summary>
    /// How far each fight spot is from the player's lead character.
    /// </summary>
    public float SpotDistance { get; init; } = 250;

    /// <summary>
    /// Game seconds before an undecided fight is a draw.
    /// </summary>
    public float TimeoutSeconds { get; init; } = 300;

    /// <summary>
    /// Minutes a load of the arena save may take before the tool gives up (a save loads in about 20 s on a gaming PC; a first load on a machine
    /// without a GPU takes about 10 minutes).
    /// </summary>
    public double LoadMinutes { get; init; } = 3;

    /// <summary>
    /// Real minutes to wait for one fight's result; null: the fight's game time at speed 5 doubled, plus a minute. A machine that can't run the
    /// game at speed 5 (no GPU) needs more.
    /// </summary>
    public double? FightWaitMinutes { get; init; }

    /// <summary>
    /// Extra arguments for the game the tool starts, e.g. a small <c>--size</c> and <c>--low-end</c> on a machine without a GPU.
    /// </summary>
    public string[] GameArgs { get; init; } = [];

    /// <summary>
    /// The yardstick squads are measured in: a character, or a squad file (<c>.json</c>) whose members together are one unit, so that n of the
    /// yardstick are n copies of every member.
    /// </summary>
    public string Yardstick { get; init; } = "Dust Bandit";

    /// <summary>
    /// The settings file (when there is one) under the flags given.
    /// </summary>
    public static Settings Load(CommandLine line)
    {
        var settings = File.Exists(FileName)
            ? JsonSerializer.Deserialize<Settings>(File.ReadAllText(FileName), FightRequest.Json) ?? new Settings()
            : new Settings();
        return settings with
        {
            GameExe = line.Flag("game") ?? settings.GameExe,
            KenshiDir = line.Flag("kenshi") ?? settings.KenshiDir,
            Save = line.Flag("save") ?? settings.Save,
            Headless = line.Has("headless") || settings.Headless,
            ArenaDir = line.Flag("arena") ?? settings.ArenaDir,
            RunsDir = line.Flag("runs") ?? settings.RunsDir,
        };
    }

    /// <summary>
    /// The game install.
    /// </summary>
    public GameInstall Install() =>
        (KenshiDir is { } dir ? GameInstall.Open(dir) : GameInstall.Locate())
            ?? throw new UsageException("no Kenshi install found: set KENSHI_PATH, or \"kenshiDir\" in squad-rating.json, or pass --kenshi");

    /// <summary>
    /// The arena's exchange folder.
    /// </summary>
    public ArenaFolders Arena() => new(ArenaDir ?? Path.Combine(Install().ModsDirectory, "SquadArena", "arena"));

    /// <summary>
    /// A save's folder in Meitou's own save folder.
    /// </summary>
    public static string SaveFolder(string name) =>
        Path.Combine(Environment.GetFolderPath(Environment.SpecialFolder.LocalApplicationData), "Meitou", "save", name);
}
