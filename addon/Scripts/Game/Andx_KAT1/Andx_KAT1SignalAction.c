//! Opens or closes one moving part (tailgate) by switching its animation signal between 0 and 1.
class Andx_KAT1SignalAction : ScriptedUserAction
{
	[Attribute(defvalue: "", uiwidget: UIWidgets.EditBox, desc: "Signal of the procedural animation")]
	protected string m_sSignalName;

	[Attribute(defvalue: "Open", uiwidget: UIWidgets.EditBox, desc: "Text while the part is closed")]
	protected string m_sTextOn;

	[Attribute(defvalue: "Close", uiwidget: UIWidgets.EditBox, desc: "Text while the part is open")]
	protected string m_sTextOff;

	protected int m_iSignal = -1;
	protected SignalsManagerComponent m_Signals;

	//------------------------------------------------------------------------------------------------
	override void Init(IEntity pOwnerEntity, GenericComponent pManagerComponent)
	{
		m_Signals = SignalsManagerComponent.Cast(pOwnerEntity.FindComponent(SignalsManagerComponent));
	}

	//------------------------------------------------------------------------------------------------
	protected bool FindSignal()
	{
		if (m_iSignal < 0 && m_Signals)
			m_iSignal = m_Signals.AddOrFindSignal(m_sSignalName);

		return m_iSignal >= 0;
	}

	//------------------------------------------------------------------------------------------------
	protected bool IsOpen()
	{
		return FindSignal() && m_Signals.GetSignalValue(m_iSignal) > 0.5;
	}

	//------------------------------------------------------------------------------------------------
	//! Nothing moves on a wreck
	override bool CanBeShownScript(IEntity user)
	{
		SCR_DamageManagerComponent damage = SCR_DamageManagerComponent.Cast(GetOwner().FindComponent(SCR_DamageManagerComponent));
		return !damage || !damage.IsDestroyed();
	}

	//------------------------------------------------------------------------------------------------
	override bool CanBePerformedScript(IEntity user)
	{
		return FindSignal();
	}

	//------------------------------------------------------------------------------------------------
	//! The server decides, Andx_CoreSignalsComponent shows it to all players
	override void PerformAction(IEntity pOwnerEntity, IEntity pUserEntity)
	{
		if (!FindSignal() || RplSession.Mode() == RplMode.Client)
			return;

		if (m_sSignalName == Andx_KAT1RearWinch.TAILGATE && !IsOpen())
			Andx_KAT1RearWinch.Stop(pOwnerEntity);

		Andx_CoreSignalsComponent.Set(pOwnerEntity, m_sSignalName, !IsOpen());
	}

	//------------------------------------------------------------------------------------------------
	override bool GetActionNameScript(out string outName)
	{
		if (IsOpen())
			outName = m_sTextOff;
		else
			outName = m_sTextOn;

		return true;
	}
}
