using SquadArena;

namespace SquadRating.Tests;

/// <summary>
/// The rating staircase (docs/squad-rating.md "The yardstick").
/// </summary>
public sealed class LadderTests
{
    [Fact]
    public void A_squad_that_keeps_winning_climbs_at_the_full_step()
    {
        var stairs = Ladder.Staircase.From(1);
        List<int> counts = [];
        for (int k = 0; k < 9; k++)
        {
            counts.Add(stairs.Fighters);
            stairs = stairs.After(1);
        }

        Assert.Equal([1, 2, 3, 4, 7, 10, 17, 27, 43], counts);
    }

    [Fact]
    public void The_step_shrinks_only_after_the_first_turn()
    {
        var stairs = Ladder.Staircase.From(10).After(1).After(1);
        Assert.Equal(1.6, stairs.Step, 6);

        var turned = stairs.After(0);
        Assert.True(turned.Turned);
        Assert.Equal(1.6 * 0.85, turned.Step, 6);
        Assert.Equal(16, turned.Fighters);
    }

    [Fact]
    public void The_staircase_never_passes_the_most_characters_a_fight_holds()
    {
        var stairs = Ladder.Staircase.From(50).After(1).After(1);

        Assert.Equal(Ladder.MaxCount, stairs.Fighters);
    }

    [Fact]
    public void A_squad_with_fights_starts_one_step_above_the_most_it_beat()
    {
        var squad = new SideKey("squad:bull#1", "Bull");
        SideKey Bandits(int n) => new(SideKey.YardstickPrefix + n, n + " x Dust Bandit");
        FightRecord[] history =
        [
            new("a", [squad, Bandits(4)], 0, "decided", 30),
            new("b", [Bandits(6), squad], 1, "decided", 30),
            new("c", [squad, Bandits(9)], 1, "decided", 30),
        ];
        var side = new SideRequest { Name = "Bull", Members = [new SideMember { Character = "Wild Bull" }] };

        Assert.Equal(6 * 1.6, Ladder.StartOf(side, squad.Key, history), 6);
        Assert.Equal(1, Ladder.StartOf(side, "squad:other#2", history));
    }
}
