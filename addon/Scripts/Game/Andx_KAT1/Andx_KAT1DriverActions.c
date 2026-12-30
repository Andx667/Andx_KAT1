class Andx_KAT1LightsAction : SCR_LightsPresenceUserAction
{
	//------------------------------------------------------------------------------------------------
	//! The headlamps are under their caps while the window covers are fitted
	override bool CanBePerformedScript(IEntity user)
	{
		if (!Andx_KAT1WindowCoversComponent.AreFitted(GetOwner()))
			return super.CanBePerformedScript(user);

		SetCannotPerformReason("Remove the window covers first");
		return false;
	}

	//------------------------------------------------------------------------------------------------
	//! The switch has one position for blackout and one for normal lights
	override void PerformAction(IEntity pOwnerEntity, IEntity pUserEntity)
	{
		super.PerformAction(pOwnerEntity, pUserEntity);

		BaseLightManagerComponent lights = GetLightManager();
		if (lights && RplSession.Mode() != RplMode.Client && lights.GetLightsState(ELightType.Presence))
			lights.SetLightsState(ELightType.SearchLight, false);
	}

	//------------------------------------------------------------------------------------------------
	override bool CanBeShownScript(IEntity user)
	{
		return Andx_CoreVehicle.IsDriver(user, GetOwner()) && super.CanBeShownScript(user);
	}
}

class Andx_KAT1HighBeamAction : SCR_LightsHiBeamsUserAction
{
	//------------------------------------------------------------------------------------------------
	//! The headlamps are under their caps while the window covers are fitted
	override bool CanBePerformedScript(IEntity user)
	{
		if (!Andx_KAT1WindowCoversComponent.AreFitted(GetOwner()))
			return super.CanBePerformedScript(user);

		SetCannotPerformReason("Remove the window covers first");
		return false;
	}

	//------------------------------------------------------------------------------------------------
	override bool CanBeShownScript(IEntity user)
	{
		return Andx_CoreVehicle.IsDriver(user, GetOwner()) && super.CanBeShownScript(user);
	}
}

class Andx_KAT1HazardAction : SCR_LightsHazardUserAction
{
	//------------------------------------------------------------------------------------------------
	override bool CanBeShownScript(IEntity user)
	{
		return Andx_CoreVehicle.IsDriver(user, GetOwner()) && super.CanBeShownScript(user);
	}
}
