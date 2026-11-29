using Meitou.Data.Gameplay.Bodies;
using Meitou.Simulation;
using Meitou.Simulation.Bodies;
using Meitou.Simulation.Population;

namespace SquadArena;

/// <summary>
/// Puts each member's <see cref="SideMember.Load"/> into its inventory (docs/squad-rating.md "Chases"): a first pass from the item's record weight
/// once the kit is on, then one correction from the weight that pass actually added (a worn bag can weigh its contents at a fraction). Each pass
/// gives full stacks, one cell's worth at a time: one stack larger than a cell holds would not fit anywhere.
/// </summary>
sealed class CargoLoader(PopulationData data)
{
    /// <summary>
    /// The tick after the spawn of the first pass: the kit and stats are applied on the first.
    /// </summary>
    public const int FirstTick = 2;

    /// <summary>
    /// The tick after the spawn of the correction.
    /// </summary>
    public const int CorrectionTick = 6;

    /// <summary>
    /// The weight before the first pass and the units it gave, per loaded member.
    /// </summary>
    readonly Dictionary<CharacterId, (float Before, int Given)> _first = [];

    /// <summary>
    /// The loader's step for <paramref name="ticksSinceSpawn"/>: the first pass or the correction for every loaded member.
    /// </summary>
    public void Step(World world, long ticksSinceSpawn, IReadOnlyList<(CharacterId Id, CarryLoad Load)> loaded)
    {
        if (ticksSinceSpawn != FirstTick && ticksSinceSpawn != CorrectionTick) return;

        foreach (var (id, load) in loaded)
        {
            if (Measure(world, id) is not var (weight, capacity)) continue;

            float target = load.Times * capacity;
            if (ticksSinceSpawn == FirstTick) First(world, id, load, weight, target);
            else Correct(world, id, load, weight, target);
        }
    }

    /// <summary>
    /// The first pass: enough units by the record weight.
    /// </summary>
    void First(World world, CharacterId id, CarryLoad load, float weight, float target)
    {
        float unit = data.Items.Create(load.Item)?.UnitWeight ?? 0;
        int units = UnitsFor(target, weight, unit);
        _first[id] = (weight, units);
        Give(world, id, load.Item, units, CellOf(world, id, load.Item));
    }

    /// <summary>
    /// The correction: what is still missing, by the weight each unit of the first pass really added.
    /// </summary>
    void Correct(World world, CharacterId id, CarryLoad load, float weight, float target)
    {
        if (!_first.TryGetValue(id, out var first) || first.Given <= 0) return;

        float unit = (weight - first.Before) / first.Given;
        Give(world, id, load.Item, UnitsFor(target, weight, unit), CellOf(world, id, load.Item));
    }

    /// <summary>
    /// The units of <paramref name="unitWeight"/> that bring <paramref name="weight"/> up to <paramref name="target"/>; 0 when it is there already
    /// or a unit weighs nothing.
    /// </summary>
    public static int UnitsFor(float target, float weight, float unitWeight) =>
        unitWeight <= 0 || weight >= target ? 0 : (int)MathF.Ceiling((target - weight) / unitWeight);

    /// <summary>
    /// A member's carried weight and carrying capacity, as its encumbrance factor reads them; null when it is gone.
    /// </summary>
    (float Weight, float Capacity)? Measure(World world, CharacterId id)
    {
        if (!world.Characters.TryResolveNext(id, out int slot) || world.Characters.Cold(slot) is not { Stats: { } stats, Medical: { } medical } cold)
            return null;

        float weight = cold.Inventory?.ContentWeight(skipDeath: true) ?? 0;
        float capacity = Encumbrance.Capacity(data.Bodies.Constants, stats.Strength, medical.StatMultiplier(StatsEnumerated.Strength));
        return (weight, capacity);
    }

    /// <summary>
    /// How many units of the item one cell of the member's worn bag holds (its inventory's when it wears none); at least 1.
    /// </summary>
    int CellOf(World world, CharacterId id, string item)
    {
        if (!world.Characters.TryResolveNext(id, out int slot) || world.Characters.Cold(slot)?.Inventory is not { } inventory) return 1;
        if (data.Items.Create(item) is not { } unit) return 1;

        var into = inventory.Backpack?.Contents ?? inventory;
        return Math.Max(1, into.LimitOf(unit));
    }

    /// <summary>
    /// Queues <paramref name="units"/> of the item into the member's inventory for the next tick, in stacks of at most <paramref name="cell"/>.
    /// </summary>
    static void Give(World world, CharacterId id, string item, int units, int cell)
    {
        foreach (int stack in Stacks(units, cell)) world.Defer(new DebugGiveItem(id, item, stack) { Tick = world.Tick + 1 });
    }

    /// <summary>
    /// <paramref name="units"/> split into stacks of at most <paramref name="cell"/>.
    /// </summary>
    public static IEnumerable<int> Stacks(int units, int cell)
    {
        for (int left = units; left > 0; left -= cell) yield return Math.Min(left, cell);
    }
}
