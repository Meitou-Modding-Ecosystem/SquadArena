using SquadArena;

namespace SquadRating.Tests;

/// <summary>
/// The squad files kept as evidence under results/ (results/README.md) stay readable by the rating tool, so every run can be repeated.
/// </summary>
public sealed class ResultSquadFileTests
{
    /// <summary>
    /// Every squad file under results/: the shared squads folder and the point refit's validation and refit squads.
    /// </summary>
    public static TheoryData<string> SquadFiles()
    {
        string results = Path.Combine(RepoRoot(), "results");
        string[] folders = [Path.Combine(results, "squads"), Path.Combine(results, "point-refit", "val", "squads"),
            Path.Combine(results, "point-refit", "refit", "squads")];
        var data = new TheoryData<string>();
        foreach (string file in folders.SelectMany(f => Directory.EnumerateFiles(f, "*.json", SearchOption.AllDirectories)).Order())
            data.Add(Path.GetRelativePath(results, file));
        return data;
    }

    [Theory]
    [MemberData(nameof(SquadFiles))]
    public void A_kept_squad_file_loads_with_known_stats_and_counts(string file)
    {
        var squad = SquadFile.Load(Path.Combine(RepoRoot(), "results", file));

        Assert.False(string.IsNullOrWhiteSpace(squad.Name));
        foreach (var member in squad.Members)
        {
            Assert.True(member.Count >= 1, $"{file}: a member's count is below 1");
            foreach (string stat in member.Stats?.Keys ?? Enumerable.Empty<string>())
                Assert.True(ArenaStats.TryParse(stat, out _), $"{file}: no stat named '{stat}'");
        }
    }

    /// <summary>
    /// The repository's root: the nearest folder above the test binaries that holds SquadArena.slnx.
    /// </summary>
    static string RepoRoot()
    {
        var dir = new DirectoryInfo(AppContext.BaseDirectory);
        while (dir is not null && !File.Exists(Path.Combine(dir.FullName, "SquadArena.slnx"))) dir = dir.Parent;
        return dir?.FullName ?? throw new DirectoryNotFoundException("SquadArena.slnx not found above the test binaries");
    }
}
