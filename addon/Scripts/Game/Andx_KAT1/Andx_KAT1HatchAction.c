//! Opens or closes the lid of the roof hatch. Versions with the MG3 have the ring there instead, their slot for the lid is empty.
class Andx_KAT1HatchAction : Andx_KAT1SignalAction
{
	[Attribute(defvalue: "Hatch", uiwidget: UIWidgets.EditBox, desc: "Slot of the lid")]
	protected string m_sSlot;

	//------------------------------------------------------------------------------------------------
	override bool CanBeShownScript(IEntity user)
	{
		SlotManagerComponent slots = SlotManagerComponent.Cast(GetOwner().FindComponent(SlotManagerComponent));
		if (!slots)
			return false;

		EntitySlotInfo slot = slots.GetSlotByName(m_sSlot);
		return slot && slot.GetAttachedEntity() && super.CanBeShownScript(user);
	}
}
