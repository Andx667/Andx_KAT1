//! Seats of the cabin: whoever gets up stands behind the chair. The game's own animation ends 45 cm in front of the seat, which is inside the desks, and on a server players then could not move any more.
class Andx_KAT1CabinSeat
{
	//------------------------------------------------------------------------------------------------
	//! Owner of the character. \param[in] place feet, in the coordinates of the room
	static bool GetUp(IEntity room, IEntity user, vector place)
	{
		ChimeraCharacter character = ChimeraCharacter.Cast(user);
		if (!room || !character)
			return false;

		CharacterControllerComponent controller = character.GetCharacterController();
		CompartmentAccessComponent access = character.GetCompartmentAccessComponent();
		if (!access || controller && controller.IsUnconscious())
			return false;

		vector stand[4];
		Math3D.AnglesToMatrix(Vector(user.GetYawPitchRoll()[0], 0, 0), stand); // upright, also if the truck is not
		stand[3] = room.CoordToParent(place);
		return access.GetOutVehicle_NoDoor(stand, false, false);
	}
}

class Andx_KAT1CabinGetOutAction : SCR_GetOutAction
{
	[Attribute("0 0 0", UIWidgets.Coords, "Where the player stands then, in the coordinates of the room")]
	protected vector m_vStand;

	//------------------------------------------------------------------------------------------------
	override void PerformAction(IEntity pOwnerEntity, IEntity pUserEntity)
	{
		Andx_KAT1CabinSeat.GetUp(pOwnerEntity, pUserEntity, m_vStand);
	}
}

class Andx_KAT1CabinJumpOutAction : SCR_JumpOutAction
{
	[Attribute("0 0 0", UIWidgets.Coords, "Where the player stands then, in the coordinates of the room")]
	protected vector m_vStand;

	//------------------------------------------------------------------------------------------------
	override void PerformAction(IEntity pOwnerEntity, IEntity pUserEntity)
	{
		Andx_KAT1CabinSeat.GetUp(pOwnerEntity, pUserEntity, m_vStand);
	}
}
