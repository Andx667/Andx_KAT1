//! The open tailgate hangs in front of the rear cable of the winch: nobody takes the hook there and nothing is wound in until it is closed.
class Andx_KAT1RearWinch
{
	static const string TAILGATE = "KAT1_Tailgate"; // signal
	static const string REASON = "Close the tailgate first";

	//------------------------------------------------------------------------------------------------
	static bool IsBlocked(IEntity truck)
	{
		SignalsManagerComponent signals = SignalsManagerComponent.Cast(truck.FindComponent(SignalsManagerComponent));
		if (!signals)
			return false;

		int tailgate = signals.FindSignal(TAILGATE);
		return tailgate >= 0 && signals.GetSignalValue(tailgate) > 0.5;
	}

	//------------------------------------------------------------------------------------------------
	//! Server: the tailgate comes down while the cable at the rear is being wound in
	static void Stop(IEntity truck)
	{
		Andx_CoreWinchComponent winch = Andx_CoreWinchComponent.Cast(truck.FindComponent(Andx_CoreWinchComponent));
		if (winch && winch.IsPulling() && winch.IsRear())
			winch.SetPulling(false);
	}
}

//! Take or stow the hook. Stowing works at any time.
class Andx_KAT1WinchHookAction : Andx_CoreWinchHookAction
{
	//------------------------------------------------------------------------------------------------
	protected bool IsBlocked()
	{
		return m_bRear && m_Winch && !m_Winch.GetHook() && Andx_KAT1RearWinch.IsBlocked(GetOwner());
	}

	//------------------------------------------------------------------------------------------------
	override bool CanBePerformedScript(IEntity user)
	{
		if (IsBlocked())
		{
			SetCannotPerformReason(Andx_KAT1RearWinch.REASON);
			return false;
		}

		return super.CanBePerformedScript(user);
	}

	//------------------------------------------------------------------------------------------------
	override void PerformAction(IEntity pOwnerEntity, IEntity pUserEntity)
	{
		if (!IsBlocked())
			super.PerformAction(pOwnerEntity, pUserEntity);
	}
}

//! Start or stop winding. Stopping works at any time.
class Andx_KAT1WinchPullAction : Andx_CoreWinchPullAction
{
	//------------------------------------------------------------------------------------------------
	protected bool IsBlocked()
	{
		return m_Winch && m_Winch.IsRear() && !m_Winch.IsPulling() && Andx_KAT1RearWinch.IsBlocked(GetOwner());
	}

	//------------------------------------------------------------------------------------------------
	override bool CanBePerformedScript(IEntity user)
	{
		if (IsBlocked())
		{
			SetCannotPerformReason(Andx_KAT1RearWinch.REASON);
			return false;
		}

		return super.CanBePerformedScript(user);
	}

	//------------------------------------------------------------------------------------------------
	override void PerformAction(IEntity pOwnerEntity, IEntity pUserEntity)
	{
		if (!IsBlocked())
			super.PerformAction(pOwnerEntity, pUserEntity);
	}
}

//! Start or stop winding from the cab: only the driver, who steers and holds the brakes
class Andx_KAT1WinchCabAction : Andx_KAT1WinchPullAction
{
	//------------------------------------------------------------------------------------------------
	override bool CanBeShownScript(IEntity user)
	{
		return Andx_CoreVehicle.IsDriver(user, GetOwner()) && super.CanBeShownScript(user);
	}
}
