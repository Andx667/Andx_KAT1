[ComponentEditorProps(category: "Andx/KAT1", description: "Cabin as command post or workshop: sets up ladder and tailgate, opens the door, switches the spawn point")]
class Andx_KAT1CommandPostComponentClass : ScriptComponentClass
{
}

//! Command post or workshop: the workshop has no antennas and no spawn point.
//! Ladder, door and antennas hang in the slots "Ladder", "CabinDoor" and "Antennas". They are entities without replication: the server decides on the two states here, every machine moves the parts itself.
//! Order: tailgate down, ladder to the ground, then the antennas are up, the spawn point works and the door can be opened. Packing up runs backwards.
class Andx_KAT1CommandPostComponent : ScriptComponent
{
	[Attribute(defvalue: "0", uiwidget: UIWidgets.CheckBox, desc: "Set up at the start: tailgate down, ladder out, spawn point on"), RplProp(onRplName: "OnChanged")]
	protected bool m_bSetUp;

	[Attribute(defvalue: "0", uiwidget: UIWidgets.CheckBox, desc: "Door open at the start, only while set up"), RplProp(onRplName: "OnChanged")]
	protected bool m_bDoorOpen;

	[Attribute("command post", UIWidgets.EditBox, "Name in the actions: set up ..., pack up ...")]
	protected string m_sName;

	[Attribute("0 0 0", UIWidgets.EditBox, "Upper end of the ladder while it is stowed")]
	protected vector m_vLadderStowed;

	[Attribute("0 0 0", UIWidgets.EditBox, "Upper end of the ladder at the edge of the bed")]
	protected vector m_vLadderSet;

	[Attribute("0 0 0", UIWidgets.EditBox, "Hinge of the handrail, seen from the ladder")]
	protected vector m_vRail;

	[Attribute("0 0 0", UIWidgets.EditBox, "Hinge of the door")]
	protected vector m_vHinge;

	[Attribute("21.5", UIWidgets.EditBox, "Degrees the ladder leans")]
	protected float m_fLean;

	[Attribute("0 0 0", UIWidgets.Coords, "Place of the front lamp inside")]
	protected vector m_vLampFront;

	[Attribute("0 0 0", UIWidgets.Coords, "Place of the rear lamp inside")]
	protected vector m_vLampRear;

	protected static const string TAILGATE = "KAT1_Tailgate"; // signal
	protected static const float DOOR_ANGLE = 97;
	protected static const float SET_UP_TIME = 5; // seconds
	protected static const float DOOR_TIME = 1.3;
	protected static const float TAILGATE_SHARE = 0.4; // part of the time that belongs to the tailgate
	protected static const float MAX_SPEED = 1; // metres per second, faster: packs up
	protected static const int CHECK = 500;
	protected static const float HALF_WIDTH = 1.1; // of the cabin, metres
	protected static const float LAMP_RADIUS = 4; // metres
	protected static const float LAMP_BRIGHTNESS = 4; // LV

	protected float m_fLadder; // 0 stowed, 1 set up
	protected float m_fDoor; // 0 closed, 1 open
	protected int m_iTailgate = -1;
	protected bool m_bPlaced;
	protected bool m_bMoves;
	protected ref array<LightEntity> m_aLights = {};

	//------------------------------------------------------------------------------------------------
	bool IsSetUp()
	{
		return m_bSetUp;
	}

	//------------------------------------------------------------------------------------------------
	bool IsDoorOpen()
	{
		return m_bDoorOpen;
	}

	//------------------------------------------------------------------------------------------------
	//! \return true if somebody is in the cabin, standing or sitting
	bool IsInside(IEntity user)
	{
		if (!user)
			return false;

		vector place = GetOwner().CoordToLocal(user.GetOrigin());
		return place[2] > m_vHinge[2] && place[1] > m_vHinge[1] - 0.2 && place[1] < m_vHinge[1] + 1.5 && Math.AbsFloat(place[0]) < HALF_WIDTH;
	}

	//------------------------------------------------------------------------------------------------
	string GetName()
	{
		return m_sName;
	}

	//------------------------------------------------------------------------------------------------
	//! \return true once the ladder stands: only then is there room for the door
	bool IsReady()
	{
		return m_bSetUp && m_fLadder >= 1;
	}

	//------------------------------------------------------------------------------------------------
	//! Server: changes the state for everybody
	void Set(bool setUp, bool doorOpen)
	{
		doorOpen = doorOpen && setUp;
		if (setUp == m_bSetUp && doorOpen == m_bDoorOpen)
			return;

		m_bSetUp = setUp;
		m_bDoorOpen = doorOpen;
		Replication.BumpMe();
		OnChanged();
	}

	//------------------------------------------------------------------------------------------------
	protected void OnChanged()
	{
		if (m_bMoves || !GetGame().InPlayMode())
			return;

		m_bMoves = true;
		GetGame().GetCallqueue().CallLater(Tick, 0, true, GetOwner());
	}

	//------------------------------------------------------------------------------------------------
	protected EntitySlotInfo Slot(string slotName)
	{
		SlotManagerComponent slots = SlotManagerComponent.Cast(GetOwner().FindComponent(SlotManagerComponent));
		if (!slots)
			return null;

		return slots.GetSlotByName(slotName);
	}

	//------------------------------------------------------------------------------------------------
	protected float Smooth(float value)
	{
		return value * value * (3 - 2 * value);
	}

	//------------------------------------------------------------------------------------------------
	//! Puts ladder, handrail and door where the two values say
	//! \return false while the slots are still empty
	protected bool Place()
	{
		EntitySlotInfo ladderSlot = Slot("Ladder");
		EntitySlotInfo doorSlot = Slot("CabinDoor");
		EntitySlotInfo antennas = Slot("Antennas");
		if (!ladderSlot || !doorSlot || !ladderSlot.GetAttachedEntity() || !doorSlot.GetAttachedEntity() || (antennas && !antennas.GetAttachedEntity()))
			return false;

		// stowed inside while packed up. The wreck has none: Andx_CorePartComponent hides them
		if (antennas)
		{
			if (m_fLadder >= 1 && !Andx_CoreVehicle.IsWreck(GetOwner()))
				antennas.GetAttachedEntity().SetFlags(EntityFlags.VISIBLE | EntityFlags.TRACEABLE, true);
			else
				antennas.GetAttachedEntity().ClearFlags(EntityFlags.VISIBLE | EntityFlags.TRACEABLE, true);
		}

		// in a bow: away from the cabin, then down to the edge
		float way = Smooth(Math.Clamp((m_fLadder - TAILGATE_SHARE) / (1 - TAILGATE_SHARE), 0, 1));
		vector middle = (m_vLadderStowed + m_vLadderSet) * 0.5 + "0 0.45 -0.7";
		float lean = m_fLean * Math.DEG2RAD * way;
		vector ladder[4];
		ladder[0] = "1 0 0";
		ladder[1] = Vector(0, Math.Cos(lean), Math.Sin(lean));
		ladder[2] = Vector(0, -Math.Sin(lean), Math.Cos(lean));
		ladder[3] = m_vLadderStowed * ((1 - way) * (1 - way)) + middle * (2 * way * (1 - way)) + m_vLadderSet * (way * way);
		ladderSlot.OverrideTransformLS(ladder);

		IEntity rail = ladderSlot.GetAttachedEntity().GetChildren();
		if (rail)
		{
			vector turned[4];
			Turn(90 * way, m_vRail, turned);
			rail.SetLocalTransform(turned);
			rail.Update();
		}

		vector door[4];
		Turn(DOOR_ANGLE * Smooth(m_fDoor), m_vHinge, door);
		doorSlot.OverrideTransformLS(door);
		return true;
	}

	//------------------------------------------------------------------------------------------------
	//! Turned about the upright axis, so that what points to the left swings to the rear
	protected void Turn(float degrees, vector place, out vector transform[4])
	{
		float angle = degrees * Math.DEG2RAD;
		transform[0] = Vector(Math.Cos(angle), 0, Math.Sin(angle));
		transform[1] = "0 1 0";
		transform[2] = Vector(-Math.Sin(angle), 0, Math.Cos(angle));
		transform[3] = place;
	}

	//------------------------------------------------------------------------------------------------
	//! By timer, not EOnFrame: the engine does not call that on clients for vehicles they do not simulate
	protected void Tick(IEntity owner)
	{
		if (!owner)
			return;

		float timeSlice = owner.GetWorld().GetTimeSlice();
		float ladder = m_bSetUp;
		float door = m_bSetUp && m_bDoorOpen;
		if (m_bPlaced)
		{
			// the door needs the ladder out of its way, the ladder waits for the door
			if (door == 0 || m_fLadder >= 1)
				m_fDoor = Approach(m_fDoor, door, timeSlice / DOOR_TIME);
			if (ladder == 1 || m_fDoor <= 0)
				m_fLadder = Approach(m_fLadder, ladder, timeSlice / SET_UP_TIME);
		}
		else // first time: at once, without movement
		{
			m_fLadder = ladder;
			m_fDoor = door;
		}

		if (!Place())
			return;

		m_bPlaced = true;
		SetLamps(m_fLadder > 0 && !Andx_CoreVehicle.IsWreck(owner));
		if (Replication.IsServer())
			SetTailgate(m_bSetUp || m_fLadder > TAILGATE_SHARE);
		if (m_fLadder == ladder && m_fDoor == door)
		{
			m_bMoves = false;
			GetGame().GetCallqueue().Remove(Tick);
		}
	}

	//------------------------------------------------------------------------------------------------
	//! Light in the cabin, displays and lamps glow: only while the cabin is set up. A server without a picture needs none. The walls keep the light inside by their shadow
	protected void SetLamps(bool on)
	{
		EntitySlotInfo room = Slot("Crew");
		if (room && room.GetAttachedEntity())
		{
			ParametricMaterialInstanceComponent glow = ParametricMaterialInstanceComponent.Cast(room.GetAttachedEntity().FindComponent(ParametricMaterialInstanceComponent));
			if (glow && glow.GetEmissiveM() != on)
				glow.SetEmissiveMultiplier(on);
		}

		if (!on)
		{
			foreach (LightEntity light : m_aLights)
			{
				if (light)
					delete light;
			}

			m_aLights.Clear();
			return;
		}

		if (!m_aLights.IsEmpty() || System.IsConsoleApp())
			return;

		array<vector> places = {m_vLampFront, m_vLampRear}; // a list of points in the prefab is read wrongly
		foreach (vector place : places)
		{
			LightEntity light = LightEntity.CreateLight(LightType.POINT, LightFlags.CASTSHADOW, LAMP_RADIUS, Color.FromRGBA(255, 247, 228, 255), LAMP_BRIGHTNESS, GetOwner().CoordToParent(place));
			if (!light)
				continue;

			GetOwner().AddChild(light, -1, EAddChildFlags.AUTO_TRANSFORM);
			light.SetOrigin(GetOwner().CoordToParent(place)); // attaching has moved it
			light.SetLensFlareType(LightLensFlareType.Disabled);
			m_aLights.Insert(light);
		}
	}

	//------------------------------------------------------------------------------------------------
	protected float Approach(float value, float target, float pace)
	{
		if (value < target)
			return Math.Min(value + pace, target);

		return Math.Max(value - pace, target);
	}

	//------------------------------------------------------------------------------------------------
	protected bool FindTailgate(out SignalsManagerComponent signals)
	{
		signals = SignalsManagerComponent.Cast(GetOwner().FindComponent(SignalsManagerComponent));
		if (signals && m_iTailgate < 0)
			m_iTailgate = signals.AddOrFindSignal(TAILGATE);

		return signals && m_iTailgate >= 0;
	}

	//------------------------------------------------------------------------------------------------
	protected void SetTailgate(bool open)
	{
		SignalsManagerComponent signals;
		if (FindTailgate(signals) && signals.GetSignalValue(m_iTailgate) != open)
		{
			if (open)
				Andx_KAT1RearWinch.Stop(GetOwner());

			Andx_CoreSignalsComponent.Set(GetOwner(), TAILGATE, open);
		}
	}

	//------------------------------------------------------------------------------------------------
	//! Everywhere: dark once destroyed. Server: packs up when the truck drives off or somebody closes the tailgate, and keeps the spawn point in step
	protected void Check(IEntity owner)
	{
		if (!owner)
			return;

		bool wreck = Andx_CoreVehicle.IsWreck(owner);
		if (wreck && !m_aLights.IsEmpty())
			SetLamps(false);

		if (!Replication.IsServer())
			return;

		if (m_bSetUp && !wreck)
		{
			SignalsManagerComponent signals;
			Physics physics = owner.GetPhysics();
			bool drives = physics && physics.GetVelocity().Length() > MAX_SPEED;
			bool closed = IsReady() && FindTailgate(signals) && signals.GetSignalValue(m_iTailgate) < 0.5;
			if (drives || closed)
			{
				if (closed)
					Andx_CoreSignalsComponent.Set(owner, TAILGATE, 1); // it closes last
				Set(false, false);
			}
		}

		SCR_SpawnPoint spawnPoint = FindSpawnPoint();
		if (spawnPoint)
			spawnPoint.SetSpawnPointEnabled_S(IsReady() && !wreck);
	}

	//------------------------------------------------------------------------------------------------
	//! The game deletes its own command box with a wreck and the spawn point with it. Ours stays as a burnt one
	protected SCR_SpawnPoint FindSpawnPoint()
	{
		EntitySlotInfo cabin = Slot("Cargo");
		if (!cabin || !cabin.GetAttachedEntity())
			return null;

		IEntity child = cabin.GetAttachedEntity().GetChildren();
		while (child)
		{
			SCR_SpawnPoint spawnPoint = SCR_SpawnPoint.Cast(child);
			if (spawnPoint)
				return spawnPoint;

			child = child.GetSibling();
		}

		return null;
	}

	//------------------------------------------------------------------------------------------------
	//! For players who join later: they see the parts at their place at once
	override bool RplSave(ScriptBitWriter writer)
	{
		writer.WriteBool(m_bSetUp);
		writer.WriteBool(m_bDoorOpen);
		return true;
	}

	//------------------------------------------------------------------------------------------------
	override bool RplLoad(ScriptBitReader reader)
	{
		if (!reader.ReadBool(m_bSetUp) || !reader.ReadBool(m_bDoorOpen))
			return false;

		m_bPlaced = false;
		OnChanged();
		return true;
	}

	//------------------------------------------------------------------------------------------------
	override void OnPostInit(IEntity owner)
	{
		super.OnPostInit(owner);
		if (!GetGame().InPlayMode())
			return;

		OnChanged();
		GetGame().GetCallqueue().CallLater(Check, CHECK, true, owner);
	}

	//------------------------------------------------------------------------------------------------
	override void OnDelete(IEntity owner)
	{
		if (GetGame() && GetGame().GetCallqueue())
		{
			GetGame().GetCallqueue().Remove(Check);
			GetGame().GetCallqueue().Remove(Tick);
		}

		m_aLights.Clear(); // children, deleted with the truck
		super.OnDelete(owner);
	}
}

//! At the rear: sets the command post or the workshop up, or packs it up
class Andx_KAT1CommandPostAction : ScriptedUserAction
{
	protected Andx_KAT1CommandPostComponent m_Post;

	//------------------------------------------------------------------------------------------------
	override void Init(IEntity pOwnerEntity, GenericComponent pManagerComponent)
	{
		m_Post = Andx_KAT1CommandPostComponent.Cast(pOwnerEntity.FindComponent(Andx_KAT1CommandPostComponent));
	}

	//------------------------------------------------------------------------------------------------
	override bool CanBeShownScript(IEntity user)
	{
		return m_Post && ChimeraCharacter.Cast(user) && !Andx_CoreVehicle.IsWreck(GetOwner());
	}

	//------------------------------------------------------------------------------------------------
	override void PerformAction(IEntity pOwnerEntity, IEntity pUserEntity)
	{
		if (Replication.IsServer() && CanBeShownScript(pUserEntity))
			m_Post.Set(!m_Post.IsSetUp(), false);
	}

	//------------------------------------------------------------------------------------------------
	override bool GetActionNameScript(out string outName)
	{
		if (m_Post && m_Post.IsSetUp())
			outName = "Pack up " + m_Post.GetName();
		else if (m_Post)
			outName = "Set up " + m_Post.GetName();

		return true;
	}
}

//! Door of the cabin, only while it is set up
class Andx_KAT1CabinDoorAction : Andx_KAT1CommandPostAction
{
	//------------------------------------------------------------------------------------------------
	override bool CanBeShownScript(IEntity user)
	{
		return super.CanBeShownScript(user) && m_Post.IsReady();
	}

	//------------------------------------------------------------------------------------------------
	override void PerformAction(IEntity pOwnerEntity, IEntity pUserEntity)
	{
		if (Replication.IsServer() && CanBeShownScript(pUserEntity))
			m_Post.Set(true, !m_Post.IsDoorOpen());
	}

	//------------------------------------------------------------------------------------------------
	override bool GetActionNameScript(out string outName)
	{
		if (m_Post && m_Post.IsDoorOpen())
			outName = "Close cabin door";
		else
			outName = "Open cabin door";

		return true;
	}
}

//! Game Master, properties of command post and workshop: set up or packed up
[BaseContainerProps(), SCR_BaseEditorAttributeCustomTitle()]
class Andx_KAT1CommandPostEditorAttribute : SCR_BaseEditorAttribute
{
	//------------------------------------------------------------------------------------------------
	protected Andx_KAT1CommandPostComponent Get(Managed item)
	{
		SCR_EditableEntityComponent editable = SCR_EditableEntityComponent.Cast(item);
		if (!editable || !editable.GetOwner() || Andx_CoreVehicle.IsWreck(editable.GetOwner()))
			return null;

		return Andx_KAT1CommandPostComponent.Cast(editable.GetOwner().FindComponent(Andx_KAT1CommandPostComponent));
	}

	//------------------------------------------------------------------------------------------------
	override SCR_BaseEditorAttributeVar ReadVariable(Managed item, SCR_AttributesManagerEditorComponent manager)
	{
		Andx_KAT1CommandPostComponent post = Get(item);
		if (!post)
			return null;

		return SCR_BaseEditorAttributeVar.CreateBool(post.IsSetUp());
	}

	//------------------------------------------------------------------------------------------------
	override void WriteVariable(Managed item, SCR_BaseEditorAttributeVar var, SCR_AttributesManagerEditorComponent manager, int playerID)
	{
		Andx_KAT1CommandPostComponent post = Get(item);
		if (var && post)
			post.Set(var.GetBool(), post.IsDoorOpen());
	}
}
