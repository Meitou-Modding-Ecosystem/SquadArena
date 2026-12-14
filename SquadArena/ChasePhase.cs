using System.Numerics;
using Meitou.Simulation;

namespace SquadArena;

/// <summary>
/// The run of a chase until the catch (docs/squad-rating.md "Chases"): the runners make for a point <see cref="ChaseRules.Escape"/> on, straight
/// away from the chasers, and keep together: a runner more than <see cref="Lead"/> ahead of the rearmost stops until it closes up, so the
/// caravan goes at its slowest member's pace. The caravan is caught the first tick a standing chaser is within <see cref="ChaseRules.CatchRange"/>
/// of a standing runner; it escapes once its rearmost standing member has gone <see cref="ChaseRules.Escape"/> from where the rearmost started.
/// </summary>
sealed class ChasePhase
{
    /// <summary>
    /// How far a runner may get ahead of the rearmost before it waits.
    /// </summary>
    public const float Lead = 8;

    /// <summary>
    /// How often the runners' orders are checked (a third of a second).
    /// </summary>
    const int PaceTicks = 10;

    /// <summary>
    /// The rules.
    /// </summary>
    readonly ChaseRules _rules;

    /// <summary>
    /// The way the runners go: away from the chasers along Z.
    /// </summary>
    readonly Vector2 _away;

    /// <summary>
    /// The fight's centre.
    /// </summary>
    readonly Vector2 _centre;

    /// <summary>
    /// The rearmost runner's progress along <see cref="_away"/> at the first order.
    /// </summary>
    float _startRear = float.NaN;

    /// <summary>
    /// Whether each runner was last told to wait (true) or to go (false); missing: no order yet.
    /// </summary>
    readonly Dictionary<CharacterId, bool> _waiting = [];

    /// <summary>
    /// A chase by <paramref name="rules"/> round <paramref name="centre"/>.
    /// </summary>
    public ChasePhase(ChaseRules rules, Vector2 centre)
    {
        _rules = rules;
        _centre = centre;
        _away = new Vector2(0, rules.Runner == 0 ? -1 : 1);
    }

    /// <summary>
    /// The side that runs.
    /// </summary>
    public int Runner => _rules.Runner;

    /// <summary>
    /// The game seconds of the catch; null until then.
    /// </summary>
    public float? CaughtSeconds { get; private set; }

    /// <summary>
    /// How far the rearmost runner has got from where the rearmost started, at the last step.
    /// </summary>
    public float Progress { get; private set; }

    /// <summary>
    /// The chaser who made the catch; null until then.
    /// </summary>
    public CharacterId? Catcher { get; private set; }

    /// <summary>
    /// One tick before the catch: true once the runners have escaped. Sets <see cref="CaughtSeconds"/> at the catch.
    /// </summary>
    public bool Step(World world, List<CharacterId> runners, List<CharacterId> chasers, float seconds, long ticksSinceStart)
    {
        if (runners.Count == 0) return false;

        var at = runners.Select(id => ArenaFight.Ground(world, id)).ToList();
        if (float.IsNaN(_startRear)) _startRear = at.Min(ProgressOf);
        Progress = at.Min(ProgressOf) - _startRear;
        if (CatcherOf(world, chasers, at) is { } catcher)
        {
            CaughtSeconds = seconds;
            Catcher = catcher;
            return false;
        }

        float rear = at.Min(ProgressOf);
        if (rear - _startRear >= _rules.Escape) return true;
        if (ticksSinceStart % PaceTicks == 0) Pace(world, runners, at, rear);
        return false;
    }

    /// <summary>
    /// A runner's progress along the way out.
    /// </summary>
    float ProgressOf(Vector2 at) => Vector2.Dot(at - _centre, _away);

    /// <summary>
    /// The first standing chaser within the catch range of a runner, or null.
    /// </summary>
    CharacterId? CatcherOf(World world, List<CharacterId> chasers, List<Vector2> runners)
    {
        float range = _rules.CatchRange * _rules.CatchRange;
        foreach (var id in chasers)
        {
            var here = ArenaFight.Ground(world, id);
            if (runners.Any(r => Vector2.DistanceSquared(here, r) <= range)) return id;
        }

        return null;
    }

    /// <summary>
    /// Tells each runner to go on or to wait for the rearmost; an order goes out only when that changes.
    /// </summary>
    void Pace(World world, List<CharacterId> runners, List<Vector2> at, float rear)
    {
        for (int i = 0; i < runners.Count; i++)
        {
            bool wait = Waits(ProgressOf(at[i]), rear);
            if (_waiting.TryGetValue(runners[i], out bool was) && was == wait) continue;

            _waiting[runners[i]] = wait;
            var to = wait ? at[i] : Goal(at[i]);
            world.Defer(new MoveOrder([runners[i]], new Vector3(to.X, 0, to.Y)) { Tick = world.Tick + 1 });
        }
    }

    /// <summary>
    /// Whether a runner at <paramref name="progress"/> waits for the rearmost at <paramref name="rear"/>.
    /// </summary>
    public static bool Waits(float progress, float rear) => progress - rear > Lead;

    /// <summary>
    /// The runner's goal: its own lane, past the escape line.
    /// </summary>
    Vector2 Goal(Vector2 at)
    {
        float across = at.X - _centre.X;
        float beyond = _startRear + _rules.Escape + 50;
        return _centre + new Vector2(across, 0) + _away * beyond;
    }
}
