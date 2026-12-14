using SquadArena;

namespace SquadRating;

/// <summary>
/// Measures a squad against the yardstick (docs/squad-rating.md "The yardstick"): an up-and-down staircase over the count of yardstick characters,
/// up after a win and down after a loss, in steps of ×1.6 until the first loss and then shrinking to ×1.15, so the fights gather round the count the squad beats half the
/// time, where each fight says the most. The squad takes side 0 and side 1 in turn. The fit (<see cref="RatingModel"/>) then uses every fight.
/// </summary>
sealed class Ladder(FightRunner runner, SideMember[] yardstickUnit, string yardstickName)
{
    /// <summary>
    /// The most yardstick characters in one fight.
    /// </summary>
    public const int MaxCount = 60;

    /// <summary>
    /// The first and last staircase step.
    /// </summary>
    const double FirstStep = 1.6, LastStep = 1.15;

    /// <summary>
    /// Runs <paramref name="fights"/> fights of the squad against the yardstick, starting at <paramref name="start"/> characters.
    /// </summary>
    public void Climb(Contender squad, int fights, double start)
    {
        var stairs = Staircase.From(start);
        for (int k = 0; k < fights; k++)
        {
            var yardstick = Yardstick(stairs.Fighters);
            bool first = k % 2 == 0;
            var record = first ? runner.Fight(squad, yardstick) : runner.Fight(yardstick, squad);
            stairs = stairs.After(record.Score(first ? 0 : 1));
        }
    }

    /// <summary>
    /// <paramref name="n"/> yardstick units as a side: every member of the unit <paramref name="n"/> times over.
    /// </summary>
    public Contender Yardstick(int n) => new(new SideKey(SideKey.YardstickPrefix + n, $"{n} x {yardstickName}"),
        new SideRequest { Name = $"{n} x {yardstickName}", Members = UnitTimes(yardstickUnit, n) });

    /// <summary>
    /// The members of <paramref name="unit"/> with every count times <paramref name="n"/>.
    /// </summary>
    public static SideMember[] UnitTimes(SideMember[] unit, int n) => [.. unit.Select(m => m with { Count = m.Count * n })];

    /// <summary>
    /// Where a squad's staircase starts: one step above the most yardstick characters it has beaten in <paramref name="history"/>, so a squad
    /// rated again goes on from where its last staircase stopped; without a win there, its listed fighters (a template line counts 3).
    /// </summary>
    public static double StartOf(SideRequest side, string key, IEnumerable<FightRecord> history)
    {
        int beaten = history.Select(f => Beaten(f, key)).DefaultIfEmpty(0).Max();
        return beaten > 0 ? Math.Min(MaxCount, beaten * FirstStep) : StartOf(side);
    }

    /// <summary>
    /// Where a squad's staircase starts without fights: its listed fighters (a template line counts 3).
    /// </summary>
    public static double StartOf(SideRequest side) => Math.Max(1, side.Members.Sum(m => m.Template is null ? m.Count : 3 * m.Count));

    /// <summary>
    /// The yardstick count <paramref name="key"/> beat in <paramref name="fight"/>, or 0 when it did not beat a yardstick there.
    /// </summary>
    static int Beaten(FightRecord fight, string key)
    {
        for (int side = 0; side < 2; side++)
        {
            if (fight.Sides[side].Key != key || fight.Score(side) < 1) continue;
            if (fight.Sides[1 - side].YardstickCount is { } count) return count;
        }

        return 0;
    }

    /// <summary>
    /// A staircase's state: the count it fights next, its step, the way it last moved (+1 up, -1 down, 0 not yet) and whether it has turned.
    /// It climbs by the first step after every win until its first loss, then shrinks the step at each fight towards the last step, so a strong
    /// squad reaches its level within a few fights instead of crawling up on a step that has already shrunk.
    /// </summary>
    public readonly record struct Staircase(double Count, double Step, int Direction, bool Turned)
    {
        /// <summary>
        /// A staircase that starts at <paramref name="count"/> characters.
        /// </summary>
        public static Staircase From(double count) => new(Math.Clamp(count, 1, MaxCount), FirstStep, 0, false);

        /// <summary>
        /// The yardstick characters of the next fight.
        /// </summary>
        public int Fighters => (int)Math.Clamp(Math.Round(Count), 1, MaxCount);

        /// <summary>
        /// The staircase after a fight the squad scored <paramref name="score"/> in (1 win, 0.5 draw, 0 loss).
        /// </summary>
        public Staircase After(double score)
        {
            int direction = score > 0.5 ? 1 : score < 0.5 ? -1 : 0;
            bool turned = Turned || (direction != 0 && Direction != 0 && direction != Direction);

            double count = Math.Clamp(direction > 0 ? Count * Step : direction < 0 ? Count / Step : Count, 1, MaxCount);
            double step = turned ? Math.Max(LastStep, Step * 0.85) : Step;
            return new Staircase(count, step, direction == 0 ? Direction : direction, turned);
        }
    }
}
