[ComponentEditorProps(category: "Andx/KAT1", description: "Lifts the lid of the roof hatch out of its ring, swivels it and lowers it on the roof")]
class Andx_KAT1HatchComponentClass : ScriptComponentClass
{
}

//! One signal says open or closed (set by the server, Andx_KAT1SignalsComponent); the two movements of the lid follow from it on every computer.
class Andx_KAT1HatchComponent : ScriptComponent
{
	protected static const string OPEN = "KAT1_Hatch";
	protected static const string LIFT = "KAT1_HatchLift";
	protected static const string TURN = "KAT1_HatchTurn";
	protected static const float DURATION = 1.8; // s
	protected static const float LIFT_SHARE = 0.2; // of the duration, for lifting and again for lowering
	protected static const float REST = 0.1; // of the full lift, where the open lid lies on the roof

	protected SignalsManagerComponent m_Signals;
	protected int m_iOpen;
	protected int m_iLift;
	protected int m_iTurn;
	protected float m_fPosition; // 0 closed, 1 open

	//------------------------------------------------------------------------------------------------
	override void OnPostInit(IEntity owner)
	{
		super.OnPostInit(owner);
		SetEventMask(owner, EntityEvent.INIT);
	}

	//------------------------------------------------------------------------------------------------
	override void EOnInit(IEntity owner)
	{
		m_Signals = SignalsManagerComponent.Cast(owner.FindComponent(SignalsManagerComponent));
		if (!m_Signals || !GetGame().InPlayMode())
			return;

		m_iOpen = m_Signals.AddOrFindSignal(OPEN);
		m_iLift = m_Signals.AddOrFindSignal(LIFT);
		m_iTurn = m_Signals.AddOrFindSignal(TURN);
		GetGame().GetCallqueue().CallLater(Tick, 0, true, owner);
	}

	//------------------------------------------------------------------------------------------------
	override void OnDelete(IEntity owner)
	{
		if (GetGame() && GetGame().GetCallqueue())
			GetGame().GetCallqueue().Remove(Tick);

		super.OnDelete(owner);
	}

	//------------------------------------------------------------------------------------------------
	//! By timer, not EOnFrame: the engine does not call that on clients for vehicles they do not simulate
	protected void Tick(IEntity owner)
	{
		if (!owner)
			return;

		float target = 0;
		if (m_Signals.GetSignalValue(m_iOpen) > 0.5)
			target = 1;

		if (m_fPosition == target)
			return;

		float step = owner.GetWorld().GetTimeSlice() / DURATION;
		if (target > m_fPosition)
			m_fPosition = Math.Min(m_fPosition + step, 1);
		else
			m_fPosition = Math.Max(m_fPosition - step, 0);

		float turn = Math.Clamp((m_fPosition - LIFT_SHARE) / (1 - 2 * LIFT_SHARE), 0, 1);
		float lift = Math.Min(m_fPosition / LIFT_SHARE, 1);
		if (m_fPosition > 1 - LIFT_SHARE)
			lift = REST + (1 - REST) * (1 - m_fPosition) / LIFT_SHARE;

		m_Signals.SetSignalValue(m_iLift, lift);
		m_Signals.SetSignalValue(m_iTurn, turn * turn * (3 - 2 * turn));
	}
}
