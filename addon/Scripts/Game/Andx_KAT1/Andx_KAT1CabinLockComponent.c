[EntityEditorProps(category: "Andx/KAT1", description: "Seats of the cabin: nobody gets in while its door is closed")]
class Andx_KAT1CabinLockComponentClass : SCR_BaseLockComponentClass
{
}

//! The game asks it before somebody gets in. Getting out always works
class Andx_KAT1CabinLockComponent : SCR_BaseLockComponent
{
	//------------------------------------------------------------------------------------------------
	protected bool IsDoorClosed()
	{
		Andx_KAT1CommandPostComponent post = Andx_KAT1CommandPostComponent.Cast(GetOwner().GetRootParent().FindComponent(Andx_KAT1CommandPostComponent));
		return post && !post.IsDoorOpen();
	}

	//------------------------------------------------------------------------------------------------
	override LocalizedString GetCannotPerformReason(IEntity user)
	{
		if (IsDoorClosed())
			return "Cabin door closed";

		return super.GetCannotPerformReason(user);
	}

	//------------------------------------------------------------------------------------------------
	override bool IsLocked(IEntity user, BaseCompartmentSlot compartmentSlot)
	{
		return IsDoorClosed() || super.IsLocked(user, compartmentSlot);
	}
}
