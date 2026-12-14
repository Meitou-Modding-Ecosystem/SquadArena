using SquadArena;

namespace SquadRating.Tests;

/// <summary>
/// Chases (docs/squad-rating.md "Chases"): the caravan keeps together, cargo tops a load up to its target, and chases are tallied apart from the
/// plain fights ratings are fitted from.
/// </summary>
public sealed class ChaseTests
{
    static readonly SideKey Bandits = new("squad:bandits#1", "bandits"), Traders = new("squad:traders#2", "traders");

    static readonly string Scenario = ChaseTally.ScenarioOf(new ChaseRules());

    [Fact]
    public void A_runner_waits_only_when_it_is_more_than_the_lead_ahead_of_the_rearmost()
    {
        Assert.False(ChasePhase.Waits(progress: 10, rear: 10));
        Assert.False(ChasePhase.Waits(progress: 10 + ChasePhase.Lead, rear: 10));
        Assert.True(ChasePhase.Waits(progress: 10.5f + ChasePhase.Lead, rear: 10));
    }

    [Theory]
    [InlineData(300, 120, 10, 18)]
    [InlineData(300, 300, 10, 0)]
    [InlineData(300, 350, 10, 0)]
    [InlineData(300, 0, 0, 0)]
    [InlineData(301, 0, 10, 31)]
    public void Cargo_tops_the_load_up_to_its_target(float target, float weight, float unit, int units)
    {
        Assert.Equal(units, CargoLoader.UnitsFor(target, weight, unit));
    }

    [Fact]
    public void Cargo_goes_in_stacks_no_larger_than_a_cell_holds()
    {
        Assert.Equal([30, 30, 10], CargoLoader.Stacks(70, 30));
        Assert.Equal([1, 1], CargoLoader.Stacks(2, 1));
        Assert.Empty(CargoLoader.Stacks(0, 30));
    }

    [Fact]
    public void A_chase_with_a_bad_rule_is_refused()
    {
        Assert.Null(FightSpawner.ChaseError(null));
        Assert.Null(FightSpawner.ChaseError(new ChaseRules()));
        Assert.NotNull(FightSpawner.ChaseError(new ChaseRules { Runner = 2 }));
        Assert.NotNull(FightSpawner.ChaseError(new ChaseRules { Escape = 0 }));
    }

    [Fact]
    public void A_chase_gap_sets_how_far_apart_the_fronts_start()
    {
        var south = FightSpawner.Offsets(1, side: 0, gap: 100);
        var north = FightSpawner.Offsets(1, side: 1, gap: 100);
        Assert.Equal(100, north[0].Y - south[0].Y, 3);
    }

    [Fact]
    public void Chases_are_tallied_from_the_chasers_side_whichever_side_each_stood_on()
    {
        FightRecord[] fights =
        [
            Chase(0, [Bandits, Traders], runner: 1, winner: 0, "decided", caught: 20),
            Chase(1, [Traders, Bandits], runner: 0, winner: 1, "decided", caught: 40),
            Chase(2, [Bandits, Traders], runner: 1, winner: 1, "escaped", caught: null),
            Chase(3, [Traders, Bandits], runner: 0, winner: 0, "decided", caught: 30),
            Chase(4, [Bandits, Traders], runner: 1, winner: -1, "timeout", caught: 10),
            new FightRecord("plain", [Bandits, Traders], 0, "decided", 30),
        ];

        var tally = ChaseTally.Of(fights, Scenario, Bandits.Key, Traders.Key);

        Assert.Equal(new ChaseTally(5, ChasersWon: 2, Escaped: 1, RunnersWon: 1, Draws: 1, Caught: 4, MedianCatch: 30), tally);
    }

    [Fact]
    public void Chases_under_other_rules_count_apart()
    {
        var other = ChaseTally.ScenarioOf(new ChaseRules { Gap = 120 });
        FightRecord[] fights = [Chase(0, [Bandits, Traders], runner: 1, winner: 0, "decided", caught: 20) with { Scenario = other }];

        Assert.Equal(0, ChaseTally.Of(fights, Scenario, Bandits.Key, Traders.Key).Fights);
    }

    [Fact]
    public void Ratings_are_fitted_from_plain_fights_only()
    {
        string dir = Path.Combine(Path.GetTempPath(), "chase-" + Guid.NewGuid().ToString("N"));
        var history = new FightHistory(dir);
        var result = new FightResult { Id = "x", Outcome = "decided" };
        history.Add(new FightRecord("plain", [Bandits, Traders], 0, "decided", 30), result);
        history.Add(Chase(1, [Bandits, Traders], runner: 1, winner: 0, "decided", caught: 20), result);

        try
        {
            Assert.Equal(["plain"], history.All().Select(f => f.Id));
            Assert.Equal(["chase-1"], history.Chases().Select(f => f.Id));
        }
        finally
        {
            Directory.Delete(dir, recursive: true);
        }
    }

    static FightRecord Chase(int n, SideKey[] sides, int runner, int winner, string outcome, float? caught) =>
        new($"chase-{n}", sides, winner, outcome, 60, Scenario, runner, caught);
}
