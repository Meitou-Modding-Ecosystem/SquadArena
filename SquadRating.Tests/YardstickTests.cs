using SquadArena;

namespace SquadRating.Tests;

/// <summary>
/// A squad-file yardstick (docs/squad-rating.md "The yardstick"): n of it are n copies of every member of its unit.
/// </summary>
public sealed class YardstickTests
{
    [Fact]
    public void N_yardstick_units_hold_every_member_n_times_over()
    {
        SideMember[] unit = [new() { Character = "guard", Count = 2 }, new() { Character = "spider" }];

        var three = Ladder.UnitTimes(unit, 3);

        Assert.Equal([("guard", 6), ("spider", 3)], three.Select(m => (m.Character!, m.Count)));
        Assert.Equal(2, unit[0].Count);
    }
}
