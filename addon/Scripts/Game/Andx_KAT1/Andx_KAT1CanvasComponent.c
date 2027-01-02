[ComponentEditorProps(category: "Andx/KAT1", description: "Canvas of the bed: put up and taken down, rear flap that opens and closes, olive or camouflaged cloth")]
class Andx_KAT1CanvasComponentClass : ScriptComponentClass
{
}

//! Cloth and flap hang in the slots "Canvas" and "Flap". They are entities without replication, so every machine sets them up from the values here.
//! They have no colliders: a canvas that is down is an entity without a model.
class Andx_KAT1CanvasComponent : ScriptComponent
{
	[Attribute(defvalue: "0", uiwidget: UIWidgets.CheckBox, desc: "Camouflaged cloth instead of plain olive"), RplProp(onRplName: "Apply")]
	protected bool m_bCamouflage;

	[Attribute(defvalue: "0", uiwidget: UIWidgets.CheckBox, desc: "Rear flap closed at the start"), RplProp(onRplName: "Apply")]
	protected bool m_bFlapClosed;

	[Attribute(defvalue: "1", uiwidget: UIWidgets.CheckBox, desc: "Canvas is up at the start"), RplProp(onRplName: "Apply")]
	protected bool m_bFitted;

	[Attribute(defvalue: "1", uiwidget: UIWidgets.CheckBox, desc: "Players and Game Masters can put it up and take it down")]
	protected bool m_bRemovable;

	[Attribute("", UIWidgets.ResourceNamePicker, desc: "Part for the slot Canvas, on trucks that start without one", params: "et")]
	protected ResourceName m_sClothPart;

	[Attribute("", UIWidgets.ResourceNamePicker, desc: "Part for the slot Flap, on trucks that start without one", params: "et")]
	protected ResourceName m_sFlapPart;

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
	protected static const ref array<string> BOARDS = {"KAT1_Board_l0", "KAT1_Board_l1", "KAT1_Board_r0", "KAT1_Board_r1"};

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
	bool IsFitted()
	{
		return m_bFitted;
	}

	//------------------------------------------------------------------------------------------------
	bool IsRemovable()
	{
		return m_bRemovable;
	}

	//------------------------------------------------------------------------------------------------
	//! The canvas is tied to the side boards
	bool AreBoardsClosed()
	{
		SignalsManagerComponent signals = SignalsManagerComponent.Cast(GetOwner().FindComponent(SignalsManagerComponent));
		if (!signals)
			return true;

		foreach (string board : BOARDS)
		{
			int signal = signals.FindSignal(board);
			if (signal >= 0 && signals.GetSignalValue(signal) > 0.5)
				return false;
		}

		return true;
	}

	//------------------------------------------------------------------------------------------------
	//! Server: puts the canvas up or takes it down for everybody. Open side boards close, players have to do that themselves before
	void SetFitted(bool fitted)
	{
		if (fitted == m_bFitted || !m_bRemovable)
			return;

		if (fitted && !AreBoardsClosed())
		{
			foreach (string board : BOARDS)
			{
				Andx_CoreSignalsComponent.Set(GetOwner(), board, 0);
			}
		}

		m_bFitted = fitted;
		Replication.BumpMe();
		Apply();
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
	protected IEntity Part(string slotName, ResourceName prefab = "")
	{
		SlotManagerComponent slots = SlotManagerComponent.Cast(GetOwner().FindComponent(SlotManagerComponent));
		if (!slots)
			return null;

		EntitySlotInfo slot = slots.GetSlotByName(slotName);
		if (!slot)
			return null;

		if (slot.GetAttachedEntity() || prefab.IsEmpty() || !GetGame().InPlayMode())
			return slot.GetAttachedEntity();

		Resource resource = Resource.Load(prefab);
		if (!resource || !resource.IsValid())
			return null;

		IEntity part = GetGame().SpawnEntityPrefabLocal(resource, GetOwner().GetWorld());
		if (part)
			slot.AttachEntity(part);

		return part;
	}

	//------------------------------------------------------------------------------------------------
	protected void Apply()
	{
		if (System.IsConsoleApp()) // nobody looks at it on a server
			return;

		GetGame().GetCallqueue().Remove(Apply);
		if (!m_bFitted && !m_sClothPart.IsEmpty() && !Part("Canvas"))
			return;

		IEntity cloth = Part("Canvas", m_sClothPart);
		IEntity flap = Part("Flap", m_sFlapPart);
		if (!cloth || !flap) // the slots are filled a little later than the vehicle
		{
			if (GetGame().InPlayMode() && m_iRetries++ < MAX_RETRIES)
				GetGame().GetCallqueue().CallLater(Apply, RETRY);
			return;
		}

		if (!m_bFitted)
		{
			cloth.SetObject(null, string.Empty);
			flap.SetObject(null, string.Empty);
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
		writer.WriteBool(m_bFitted);
		return true;
	}

	//------------------------------------------------------------------------------------------------
	override bool RplLoad(ScriptBitReader reader)
	{
		if (!reader.ReadBool(m_bCamouflage) || !reader.ReadBool(m_bFlapClosed) || !reader.ReadBool(m_bFitted))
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
		return m_Canvas && m_Canvas.IsFitted() && ChimeraCharacter.Cast(user) && !Andx_CoreVehicle.IsWreck(GetOwner());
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

//! At the rear of the bed, from outside: puts the canvas up or takes it down
class Andx_KAT1CanvasFitAction : ScriptedUserAction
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
		ChimeraCharacter character = ChimeraCharacter.Cast(user);
		return m_Canvas && m_Canvas.IsRemovable() && character && !character.IsInVehicle() && !Andx_CoreVehicle.IsWreck(GetOwner());
	}

	//------------------------------------------------------------------------------------------------
	override bool CanBePerformedScript(IEntity user)
	{
		if (!Andx_CoreVehicle.IsStanding(GetOwner()))
		{
			SetCannotPerformReason("The vehicle must stand still");
			return false;
		}

		if (!m_Canvas.IsFitted() && !m_Canvas.AreBoardsClosed())
		{
			SetCannotPerformReason("Close the side boards first");
			return false;
		}

		return true;
	}

	//------------------------------------------------------------------------------------------------
	//! Checks again: two players may have started at the same time
	override void PerformAction(IEntity pOwnerEntity, IEntity pUserEntity)
	{
		if (Replication.IsServer() && CanBeShownScript(pUserEntity) && CanBePerformedScript(pUserEntity))
			m_Canvas.SetFitted(!m_Canvas.IsFitted());
	}

	//------------------------------------------------------------------------------------------------
	override bool GetActionNameScript(out string outName)
	{
		if (m_Canvas && m_Canvas.IsFitted())
			outName = "Take down canvas";
		else
			outName = "Put up canvas";

		return true;
	}
}

//! Side board: tied to the canvas while that is up
class Andx_KAT1BoardAction : Andx_KAT1SignalAction
{
	protected Andx_KAT1CanvasComponent m_Canvas;
	protected Andx_KAT1CommandPostComponent m_Post; // command post and workshop only

	//------------------------------------------------------------------------------------------------
	override void Init(IEntity pOwnerEntity, GenericComponent pManagerComponent)
	{
		super.Init(pOwnerEntity, pManagerComponent);
		m_Canvas = Andx_KAT1CanvasComponent.Cast(pOwnerEntity.FindComponent(Andx_KAT1CanvasComponent));
		m_Post = Andx_KAT1CommandPostComponent.Cast(pOwnerEntity.FindComponent(Andx_KAT1CommandPostComponent));
	}

	//------------------------------------------------------------------------------------------------
	override bool CanBeShownScript(IEntity user)
	{
		if (m_Canvas && m_Canvas.IsFitted())
			return false;

		// not through the wall of the cabin and not from a seat
		ChimeraCharacter character = ChimeraCharacter.Cast(user);
		if ((character && character.IsInVehicle()) || (m_Post && m_Post.IsInside(user)))
			return false;

		return super.CanBeShownScript(user);
	}

	//------------------------------------------------------------------------------------------------
	//! Checks again: the canvas may have gone up meanwhile
	override void PerformAction(IEntity pOwnerEntity, IEntity pUserEntity)
	{
		if (CanBeShownScript(pUserEntity))
			super.PerformAction(pOwnerEntity, pUserEntity);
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
		if (!editable || !editable.GetOwner() || Andx_CoreVehicle.IsWreck(editable.GetOwner()))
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

//! Game Master, properties of a truck: canvas up or down
[BaseContainerProps(), SCR_BaseEditorAttributeCustomTitle()]
class Andx_KAT1CanvasFittedEditorAttribute : Andx_KAT1CanvasEditorAttribute
{
	//------------------------------------------------------------------------------------------------
	override SCR_BaseEditorAttributeVar ReadVariable(Managed item, SCR_AttributesManagerEditorComponent manager)
	{
		Andx_KAT1CanvasComponent canvas = Get(item);
		if (!canvas || !canvas.IsRemovable())
			return null;

		return SCR_BaseEditorAttributeVar.CreateBool(canvas.IsFitted());
	}

	//------------------------------------------------------------------------------------------------
	override void WriteVariable(Managed item, SCR_BaseEditorAttributeVar var, SCR_AttributesManagerEditorComponent manager, int playerID)
	{
		Andx_KAT1CanvasComponent canvas = Get(item);
		if (var && canvas)
			canvas.SetFitted(var.GetBool());
	}
}
