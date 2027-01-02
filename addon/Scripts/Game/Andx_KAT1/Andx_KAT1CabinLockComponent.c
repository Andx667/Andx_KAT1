[EntityEditorProps(category: "Andx/KAT1", description: "Seats of the cabin: nobody gets in while its door is closed")]
class Andx_KAT1CabinLockComponentClass : SCR_BaseLockComponentClass
{
}

//! The game asks it before somebody gets in. Getting out always works, and who stands in the cabin may sit down with the door closed
class Andx_KAT1CabinLockComponent : SCR_BaseLockComponent
{
	//------------------------------------------------------------------------------------------------
	protected bool IsShutOut(IEntity user)
	{
		Andx_KAT1CommandPostComponent post = Andx_KAT1CommandPostComponent.Cast(GetOwner().GetRootParent().FindComponent(Andx_KAT1CommandPostComponent));
		return post && !post.IsDoorOpen() && !post.IsInside(user);
	}

	//------------------------------------------------------------------------------------------------
	override LocalizedString GetCannotPerformReason(IEntity user)
	{
		if (IsShutOut(user))
			return "Cabin door closed";

		return super.GetCannotPerformReason(user);
	}

	//------------------------------------------------------------------------------------------------
	override bool IsLocked(IEntity user, BaseCompartmentSlot compartmentSlot)
	{
		return IsShutOut(user) || super.IsLocked(user, compartmentSlot);
	}
}
