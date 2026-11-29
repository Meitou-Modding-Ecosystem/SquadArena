using SquadArena;

namespace SquadRating;

/// <summary>
/// The outcome of a set of chases between one chasing squad and one running squad (docs/squad-rating.md "Chases"), from the chasers' side.
/// </summary>
/// <param name="Fights">Chases counted.</param>
/// <param name="ChasersWon">The caravan was caught and beaten.</param>
/// <param name="Escaped">The runners got away before the catch.</param>
/// <param name="RunnersWon">The runners were caught and beat the chasers.</param>
/// <param name="Draws">Time ran out.</param>
/// <param name="Caught">Chases with a catch.</param>
/// <param name="MedianCatch">The median game seconds to the catch; null without one.</param>
sealed record ChaseTally(int Fights, int ChasersWon, int Escaped, int RunnersWon, int Draws, int Caught, float? MedianCatch)
{
    /// <summary>
    /// The scenario name a chase by <paramref name="rules"/> is filed under; chases count together only under the same rules.
    /// </summary>
    public static string ScenarioOf(ChaseRules rules) => $"chase gap {rules.Gap:0.#} escape {rules.Escape:0.#} catch {rules.CatchRange:0.#}";

    /// <summary>
    /// Tallies the chases of <paramref name="scenario"/> between <paramref name="chasers"/> and <paramref name="runners"/>, whichever side each
    /// stood on.
    /// </summary>
    public static ChaseTally Of(IEnumerable<FightRecord> fights, string scenario, string chasers, string runners)
    {
        var mine = fights.Where(f => f.Scenario == scenario && f.Runner is { } r && f.Sides[r].Key == runners && f.Sides[1 - r].Key == chasers)
            .ToList();
        int chasersWon = mine.Count(f => f.Winner == 1 - f.Runner);
        int escaped = mine.Count(f => f.Outcome == "escaped");
        int runnersWon = mine.Count(f => f.Winner == f.Runner && f.Outcome != "escaped");
        var catches = mine.Where(f => f.CaughtSeconds is not null).Select(f => f.CaughtSeconds!.Value).Order().ToList();
        float? median = catches.Count == 0 ? null : catches[catches.Count / 2];
        return new ChaseTally(mine.Count, chasersWon, escaped, runnersWon, mine.Count - chasersWon - escaped - runnersWon, catches.Count, median);
    }

    /// <summary>
    /// The tally in one line.
    /// </summary>
    public override string ToString() =>
        $"{Fights} chases: chasers won {ChasersWon}, runners escaped {Escaped}, runners won the fight {RunnersWon}, draws {Draws}; "
        + $"caught {Caught}" + (MedianCatch is { } m ? $" (median at {m:0} s)" : "");
}
