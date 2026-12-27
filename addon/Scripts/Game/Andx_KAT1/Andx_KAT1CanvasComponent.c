[ComponentEditorProps(category: "Andx/KAT1", description: "Canvas of the bed: rear flap that opens and closes, olive or camouflaged cloth")]
class Andx_KAT1CanvasComponentClass : ScriptComponentClass
{
}

//! Cloth and flap hang in the slots "Canvas" and "Flap". They are entities without replication, so every machine sets them up from the two values here.
class Andx_KAT1CanvasComponent : ScriptComponent
{
	[Attribute(defvalue: "0", uiwidget: UIWidgets.CheckBox, desc: "Camouflaged cloth instead of plain olive"), RplProp(onRplName: "Apply")]
	protected bool m_bCamouflage;

	[Attribute(defvalue: "0", uiwidget: UIWidgets.CheckBox, desc: "Rear flap closed at the start"), RplProp(onRplName: "Apply")]
	protected bool m_bFlapClosed;

	[Attribute("", UIWidgets.ResourceNamePicker, desc: "Material of the camouflaged cloth", params: "emat")]
	protected ResourceName m_sCamouflage;

	[Attribute("", UIWidgets.ResourceNamePicker, desc: "Cloth on its bows", params: "xob")]
	protected ResourceName m_sCloth;

	[Attribute("", UIWidgets.ResourceNamePicker, desc: "Flap hanging down", params: "xob")]
	protected ResourceName m_sClosed;

	[Attribute("", UIWidgets.ResourceNamePicker, desc: "Flap rolled up", params: "xob")]
	protected ResourceName m_sOpen;

	protected static const int RETRY = 200;
	protected static const int MAX_RETRIES = 50;

	protected int m_iRetries;

	//------------------------------------------------------------------------------------------------
	bool IsCamouflaged()
	{
		return m_bCamouflage;
	}

	//------------------------------------------------------------------------------------------------
	bool IsFlapClosed()
	{
		return m_bFlapClosed;
	}

	//------------------------------------------------------------------------------------------------
	//! Server: changes canvas and flap for everybody
	void Set(bool camouflage, bool flapClosed)
	{
		if (camouflage == m_bCamouflage && flapClosed == m_bFlapClosed)
			return;

		m_bCamouflage = camouflage;
		m_bFlapClosed = flapClosed;
		Replication.BumpMe();
		Apply();
	}

	//------------------------------------------------------------------------------------------------
	protected IEntity Part(string slotName)
	{
		SlotManagerComponent slots = SlotManagerComponent.Cast(GetOwner().FindComponent(SlotManagerComponent));
		if (!slots)
			return null;

		EntitySlotInfo slot = slots.GetSlotByName(slotName);
		if (!slot)
			return null;

		return slot.GetAttachedEntity();
	}

	//------------------------------------------------------------------------------------------------
	protected void Apply()
	{
		IEntity cloth = Part("Canvas");
		IEntity flap = Part("Flap");
		if (!cloth || !flap) // the slots are filled a little later than the vehicle
		{
			if (GetGame().InPlayMode() && m_iRetries++ < MAX_RETRIES)
				GetGame().GetCallqueue().CallLater(Apply, RETRY);
			return;
		}

		string remap;
		if (m_bCamouflage)
			remap = string.Format("$remap 'Canvas' '%1';", m_sCamouflage);

		SetModel(cloth, m_sCloth, remap);
		ResourceName model = m_sOpen;
		if (m_bFlapClosed)
			model = m_sClosed;
		else
			remap = string.Empty; // rolled up it shows only its inside

		SetModel(flap, model, remap);
	}

	//------------------------------------------------------------------------------------------------
	protected void SetModel(IEntity entity, ResourceName model, string remap)
	{
		Resource resource = Resource.Load(model);
		if (resource && resource.IsValid())
			entity.SetObject(resource.GetResource().ToVObject(), remap);
	}

	//------------------------------------------------------------------------------------------------
	//! For players who join later
	override bool RplSave(ScriptBitWriter writer)
	{
		writer.WriteBool(m_bCamouflage);
		writer.WriteBool(m_bFlapClosed);
		return true;
	}

	//------------------------------------------------------------------------------------------------
	override bool RplLoad(ScriptBitReader reader)
	{
		if (!reader.ReadBool(m_bCamouflage) || !reader.ReadBool(m_bFlapClosed))
			return false;

		Apply();
		return true;
	}

	//------------------------------------------------------------------------------------------------
	override void OnPostInit(IEntity owner)
	{
		super.OnPostInit(owner);
		SetEventMask(owner, EntityEvent.INIT);
	}

	//------------------------------------------------------------------------------------------------
	override void EOnInit(IEntity owner)
	{
		Apply();
	}

	//------------------------------------------------------------------------------------------------
	override void OnDelete(IEntity owner)
	{
		if (GetGame() && GetGame().GetCallqueue())
			GetGame().GetCallqueue().Remove(Apply);

		super.OnDelete(owner);
	}

#ifdef WORKBENCH
	//------------------------------------------------------------------------------------------------
	override bool _WB_OnKeyChanged(IEntity owner, BaseContainer src, string key, BaseContainerList ownerContainers, IEntity parent)
	{
		Apply();
		return false;
	}
#endif
}

//! At the rear edge of the canvas
class Andx_KAT1CanvasFlapAction : ScriptedUserAction
{
	protected Andx_KAT1CanvasComponent m_Canvas;

	//------------------------------------------------------------------------------------------------
	override void Init(IEntity pOwnerEntity, GenericComponent pManagerComponent)
	{
		m_Canvas = Andx_KAT1CanvasComponent.Cast(pOwnerEntity.FindComponent(Andx_KAT1CanvasComponent));
	}

	//------------------------------------------------------------------------------------------------
	override bool CanBeShownScript(IEntity user)
	{
		return m_Canvas && ChimeraCharacter.Cast(user) && !Andx_KAT1MarkingsComponent.IsWreck(GetOwner());
	}

	//------------------------------------------------------------------------------------------------
	override void PerformAction(IEntity pOwnerEntity, IEntity pUserEntity)
	{
		if (Replication.IsServer() && CanBeShownScript(pUserEntity))
			m_Canvas.Set(m_Canvas.IsCamouflaged(), !m_Canvas.IsFlapClosed());
	}

	//------------------------------------------------------------------------------------------------
	override bool GetActionNameScript(out string outName)
	{
		if (m_Canvas && m_Canvas.IsFlapClosed())
			outName = "Roll up canvas flap";
		else
			outName = "Close canvas flap";

		return true;
	}
}

//! Game Master, properties of a truck: olive or camouflaged canvas
[BaseContainerProps(), SCR_BaseEditorAttributeCustomTitle()]
class Andx_KAT1CanvasEditorAttribute : SCR_BaseEditorAttribute
{
	//------------------------------------------------------------------------------------------------
	protected Andx_KAT1CanvasComponent Get(Managed item)
	{
		SCR_EditableEntityComponent editable = SCR_EditableEntityComponent.Cast(item);
		if (!editable || !editable.GetOwner() || Andx_KAT1MarkingsComponent.IsWreck(editable.GetOwner()))
			return null;

		return Andx_KAT1CanvasComponent.Cast(editable.GetOwner().FindComponent(Andx_KAT1CanvasComponent));
	}

	//------------------------------------------------------------------------------------------------
	override SCR_BaseEditorAttributeVar ReadVariable(Managed item, SCR_AttributesManagerEditorComponent manager)
	{
		Andx_KAT1CanvasComponent canvas = Get(item);
		if (!canvas)
			return null;

		return SCR_BaseEditorAttributeVar.CreateBool(canvas.IsCamouflaged());
	}

	//------------------------------------------------------------------------------------------------
	override void WriteVariable(Managed item, SCR_BaseEditorAttributeVar var, SCR_AttributesManagerEditorComponent manager, int playerID)
	{
		Andx_KAT1CanvasComponent canvas = Get(item);
		if (var && canvas)
			canvas.Set(var.GetBool(), canvas.IsFlapClosed());
	}
}
