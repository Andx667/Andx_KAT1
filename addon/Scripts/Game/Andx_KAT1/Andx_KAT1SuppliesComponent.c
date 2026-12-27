[ComponentEditorProps(category: "Andx_KAT1", description: "The supplies on the bed or in the workshop burn with the truck")]
class Andx_KAT1SuppliesComponentClass : ScriptComponentClass
{
}

//! Store, loading and unloading are the game's own. Only the wreck needs help: without this the stacks would lie on it unharmed.
class Andx_KAT1SuppliesComponent : ScriptComponent
{
	//------------------------------------------------------------------------------------------------
	override void OnPostInit(IEntity owner)
	{
		super.OnPostInit(owner);

		if (!GetGame().InPlayMode())
			return;

		SCR_DamageManagerComponent damage = SCR_DamageManagerComponent.Cast(owner.FindComponent(SCR_DamageManagerComponent));
		if (damage)
			damage.GetOnDamageStateChanged().Insert(OnDamageStateChanged);
	}

	//------------------------------------------------------------------------------------------------
	//! Only the server empties the store. An empty stack hides itself with its collider, the game replicates that.
	protected void OnDamageStateChanged(EDamageState state)
	{
		if (state != EDamageState.DESTROYED || !Replication.IsServer())
			return;

		SCR_ResourceComponent resources = SCR_ResourceComponent.Cast(GetOwner().FindComponent(SCR_ResourceComponent));
		if (!resources)
		{
			EmptyUnit();
			return;
		}

		SCR_ResourceEncapsulator store = resources.GetEncapsulator(EResourceType.SUPPLIES);
		if (store && store.GetAggregatedResourceValue() > 0)
			store.RequestConsumtion(store.GetAggregatedResourceValue());
	}

	//------------------------------------------------------------------------------------------------
	//! Workshop: the store belongs to the unit on the bed
	protected void EmptyUnit()
	{
		SlotManagerComponent slots = SlotManagerComponent.Cast(GetOwner().FindComponent(SlotManagerComponent));
		if (!slots)
			return;

		EntitySlotInfo unit = slots.GetSlotByName("Cargo");
		if (!unit || !unit.GetAttachedEntity())
			return;

		SCR_ResourceComponent resources = SCR_ResourceComponent.Cast(unit.GetAttachedEntity().FindComponent(SCR_ResourceComponent));
		if (!resources)
			return;

		SCR_ResourceContainer container = resources.GetContainer(EResourceType.SUPPLIES);
		if (container)
			container.SetResourceValue(0);
	}
}
