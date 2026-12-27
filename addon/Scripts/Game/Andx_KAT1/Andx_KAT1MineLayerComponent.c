[ComponentEditorProps(category: "Andx/KAT1", description: "Lays mines behind a towed trailer, one every few metres, from the storage of the truck in front")]
class Andx_KAT1MineLayerComponentClass : ScriptComponentClass
{
}

//! Mine layer. Takes every mine with a pressure trigger, so mines of other mods work as well. All of it happens on the server.
class Andx_KAT1MineLayerComponent : ScriptComponent
{
	[Attribute(defvalue: "0 0 -1.25", uiwidget: UIWidgets.Coords, desc: "Where the mine leaves the trailer")]
	protected vector m_vDrop;

	[Attribute(desc: "Distances between two mines to choose from, in metres")]
	protected ref array<float> m_aSpacings;

	[Attribute(defvalue: "10", desc: "Seconds until a laid mine is armed")]
	protected float m_fArmingTime;

	[Attribute(defvalue: "0.105", desc: "How deep a buried mine sits, in metres. Its top has to stay just above the ground, or no wheel ever touches it")]
	protected float m_fDepth;

	[Attribute(defvalue: "20", desc: "Highest speed for laying, in km/h")]
	protected float m_fMaxSpeed;

	[RplProp(onRplName: "OnStateChanged")]
	protected bool m_bLaying;

	[RplProp(onRplName: "OnStateChanged")]
	protected bool m_bBury = true;

	[RplProp()]
	protected int m_iSpacing;

	[RplProp()]
	protected int m_iMines;

	protected static const float INTERVAL = 0.5;

	protected Andx_KAT1TrailerComponent m_Trailer;
	protected SignalsManagerComponent m_Signals;
	protected int m_iOpenerSignal = -1;
	protected int m_iPloughSignal = -1;
	protected float m_fTimer;
	protected float m_fDriven;
	protected vector m_vLast;

	//------------------------------------------------------------------------------------------------
	bool IsLaying()
	{
		return m_bLaying;
	}

	//------------------------------------------------------------------------------------------------
	bool IsBurying()
	{
		return m_bBury;
	}

	//------------------------------------------------------------------------------------------------
	int GetMines()
	{
		return m_iMines;
	}

	//------------------------------------------------------------------------------------------------
	float GetSpacing()
	{
		if (!m_aSpacings.IsIndexValid(m_iSpacing))
			return 5;

		return m_aSpacings[m_iSpacing];
	}

	//------------------------------------------------------------------------------------------------
	bool IsTowed()
	{
		return m_Trailer && m_Trailer.IsCoupled();
	}

	//------------------------------------------------------------------------------------------------
	//! Soldier on the seat of the trailer
	IEntity GetOperator()
	{
		BaseCompartmentManagerComponent manager = BaseCompartmentManagerComponent.Cast(GetOwner().FindComponent(BaseCompartmentManagerComponent));
		if (!manager)
			return null;

		array<BaseCompartmentSlot> slots = {};
		manager.GetCompartments(slots);
		foreach (BaseCompartmentSlot slot : slots)
		{
			if (slot.GetOccupant())
				return slot.GetOccupant();
		}

		return null;
	}

	//------------------------------------------------------------------------------------------------
	//! Server
	void SetLaying(bool laying)
	{
		if (laying == m_bLaying)
			return;

		m_bLaying = laying;
		m_fDriven = GetSpacing(); // the first one right away
		m_vLast = GetOwner().CoordToParent(m_vDrop);
		OnStateChanged();
		Replication.BumpMe();
	}

	//------------------------------------------------------------------------------------------------
	//! Server
	void SetBurying(bool bury)
	{
		m_bBury = bury;
		OnStateChanged();
		Replication.BumpMe();
	}

	//------------------------------------------------------------------------------------------------
	//! Server
	void NextSpacing()
	{
		if (m_aSpacings.IsEmpty())
			return;

		m_iSpacing = (m_iSpacing + 1) % m_aSpacings.Count();
		Replication.BumpMe();
	}

	//------------------------------------------------------------------------------------------------
	//! The ploughs only go into the ground for burying
	protected void OnStateChanged()
	{
		if (!m_Signals || m_iOpenerSignal < 0)
			return;

		m_Signals.SetSignalValue(m_iOpenerSignal, m_bLaying && m_bBury);
		m_Signals.SetSignalValue(m_iPloughSignal, m_bLaying && m_bBury);
	}

	//------------------------------------------------------------------------------------------------
	override void OnPostInit(IEntity owner)
	{
		super.OnPostInit(owner);

		if (GetGame().InPlayMode())
			SetEventMask(owner, EntityEvent.INIT | EntityEvent.FIXEDFRAME);
	}

	//------------------------------------------------------------------------------------------------
	override void EOnInit(IEntity owner)
	{
		m_Trailer = Andx_KAT1TrailerComponent.Cast(owner.FindComponent(Andx_KAT1TrailerComponent));
		m_Signals = SignalsManagerComponent.Cast(owner.FindComponent(SignalsManagerComponent));
		if (m_Signals)
		{
			m_iOpenerSignal = m_Signals.AddOrFindSignal("KAT1_Opener");
			m_iPloughSignal = m_Signals.AddOrFindSignal("KAT1_Plough");
		}

		OnStateChanged();
	}

	//------------------------------------------------------------------------------------------------
	protected InventoryStorageManagerComponent GetStorage()
	{
		if (!IsTowed() || !m_Trailer.GetTruck())
			return null;

		return InventoryStorageManagerComponent.Cast(m_Trailer.GetTruck().FindComponent(InventoryStorageManagerComponent));
	}

	//------------------------------------------------------------------------------------------------
	protected int FindMines(notnull array<IEntity> mines)
	{
		InventoryStorageManagerComponent storage = GetStorage();
		if (!storage)
			return 0;

		array<typename> query = {SCR_PressureTriggerComponent};
		return storage.FindItemsWithComponents(mines, query);
	}

	//------------------------------------------------------------------------------------------------
	override void EOnFixedFrame(IEntity owner, float timeSlice)
	{
		if (!Replication.IsServer())
			return;

		m_fTimer -= timeSlice;
		if (m_fTimer <= 0)
		{
			m_fTimer = INTERVAL;
			Count();
			if (m_bLaying && (!IsTowed() || !GetOperator() || m_iMines == 0 || Andx_KAT1PartComponent.IsWreck(owner)))
				SetLaying(false);
		}

		if (!m_bLaying)
			return;

		vector position = owner.CoordToParent(m_vDrop);
		vector step = position - m_vLast;
		m_vLast = position;
		float forward = vector.Dot(step, owner.GetWorldTransformAxis(2));
		if (forward <= 0 || forward / timeSlice * 3.6 > m_fMaxSpeed)
			return;

		m_fDriven += forward;
		if (m_fDriven < GetSpacing())
			return;

		m_fDriven = 0;
		Lay(owner, position);
	}

	//------------------------------------------------------------------------------------------------
	//! Only while somebody could need the number
	protected void Count()
	{
		int mines;
		if (IsTowed() && GetOperator())
		{
			array<IEntity> found = {};
			mines = FindMines(found);
		}

		if (mines == m_iMines)
			return;

		m_iMines = mines;
		Replication.BumpMe();
	}

	//------------------------------------------------------------------------------------------------
	protected void Lay(IEntity owner, vector position)
	{
		array<IEntity> mines = {};
		if (FindMines(mines) == 0)
			return;

		// earth can be ploughed, a bridge or a slab of concrete cannot
		vector normal;
		bool earth;
		position = Ground(owner, position, normal, earth);
		vector transform[4];
		Math3D.AnglesToMatrix(Vector(Math.RandomFloat(0, 360), 0, 0), transform);
		vector forward = transform[2];
		transform[0] = SCR_Math3D.Cross(normal, forward).Normalized();
		transform[1] = normal;
		transform[2] = SCR_Math3D.Cross(transform[0], normal).Normalized();
		transform[3] = position;
		if (m_bBury && earth)
			transform[3] = position - normal * m_fDepth;

		Resource prefab = Resource.Load(EntityUtils.GetEntityPrefabName(mines[0]));
		if (!prefab.IsValid() || !GetStorage().TryDeleteItem(mines[0]))
			return;

		EntitySpawnParams params = new EntitySpawnParams();
		params.TransformMode = ETransformMode.WORLD;
		params.Transform = transform;
		IEntity mine = GetGame().SpawnEntityPrefab(prefab, GetGame().GetWorld(), params);
		if (!mine)
			return;

		SCR_PressureTriggerComponent trigger = SCR_PressureTriggerComponent.Cast(mine.FindComponent(SCR_PressureTriggerComponent));
		IEntity user = GetOperator();
		if (user)
			trigger.SetUser(user);

		GetGame().GetCallqueue().CallLater(Arm, m_fArmingTime * 1000, false, mine);
	}

	//------------------------------------------------------------------------------------------------
	//! Static, so that the mine is armed even when the trailer is gone by then
	protected static void Arm(IEntity mine)
	{
		if (!mine)
			return;

		// somebody picked it up
		InventoryItemComponent item = InventoryItemComponent.Cast(mine.FindComponent(InventoryItemComponent));
		if (item && item.GetParentSlot())
			return;

		SCR_PressureTriggerComponent trigger = SCR_PressureTriggerComponent.Cast(mine.FindComponent(SCR_PressureTriggerComponent));
		if (trigger && !trigger.IsActivated())
			trigger.ActivateTrigger();
	}

	//------------------------------------------------------------------------------------------------
	protected vector Ground(IEntity owner, vector position, out vector normal, out bool earth)
	{
		TraceParam trace = new TraceParam();
		trace.Start = position + vector.Up;
		trace.End = position - vector.Up * 2;
		trace.Flags = TraceFlags.WORLD | TraceFlags.ENTS;
		array<IEntity> exclude = {owner};
		if (m_Trailer.GetTruck())
			exclude.Insert(m_Trailer.GetTruck());

		trace.ExcludeArray = exclude;
		trace.LayerMask = EPhysicsLayerPresets.Projectile;
		float part = owner.GetWorld().TraceMove(trace, null);
		normal = vector.Up;
		if (part < 1)
			normal = trace.TraceNorm;

		earth = part >= 1 || GenericTerrainEntity.Cast(trace.TraceEnt) != null;
		if (part >= 1)
			position[1] = owner.GetWorld().GetSurfaceY(position[0], position[2]);
		else
			position = trace.Start + (trace.End - trace.Start) * part;

		return position;
	}
}

//! What the soldier on the seat can do at the desk
class Andx_KAT1MineLayerAction : ScriptedUserAction
{
	protected Andx_KAT1MineLayerComponent m_Layer;

	//------------------------------------------------------------------------------------------------
	override void Init(IEntity pOwnerEntity, GenericComponent pManagerComponent)
	{
		m_Layer = Andx_KAT1MineLayerComponent.Cast(pOwnerEntity.FindComponent(Andx_KAT1MineLayerComponent));
	}

	//------------------------------------------------------------------------------------------------
	override bool CanBeShownScript(IEntity user)
	{
		return m_Layer && m_Layer.GetOperator() == user && !Andx_KAT1PartComponent.IsWreck(GetOwner());
	}
}

class Andx_KAT1LayMinesAction : Andx_KAT1MineLayerAction
{
	//------------------------------------------------------------------------------------------------
	override bool CanBePerformedScript(IEntity user)
	{
		if (m_Layer.IsLaying())
			return true;

		if (!m_Layer.IsTowed())
			SetCannotPerformReason("Not coupled to a truck");
		else if (m_Layer.GetMines() == 0)
			SetCannotPerformReason("No mines on the truck");
		else
			return true;

		return false;
	}

	//------------------------------------------------------------------------------------------------
	override void PerformAction(IEntity pOwnerEntity, IEntity pUserEntity)
	{
		if (Replication.IsServer())
			m_Layer.SetLaying(!m_Layer.IsLaying());
	}

	//------------------------------------------------------------------------------------------------
	override bool GetActionNameScript(out string outName)
	{
		if (m_Layer && m_Layer.IsLaying())
			outName = string.Format("Stop laying (%1 mines left)", m_Layer.GetMines());
		else if (m_Layer)
			outName = string.Format("Start laying (%1 mines)", m_Layer.GetMines());

		return true;
	}
}

class Andx_KAT1BuryMinesAction : Andx_KAT1MineLayerAction
{
	//------------------------------------------------------------------------------------------------
	override void PerformAction(IEntity pOwnerEntity, IEntity pUserEntity)
	{
		if (Replication.IsServer())
			m_Layer.SetBurying(!m_Layer.IsBurying());
	}

	//------------------------------------------------------------------------------------------------
	override bool GetActionNameScript(out string outName)
	{
		if (m_Layer && m_Layer.IsBurying())
			outName = "Lay on the surface";
		else
			outName = "Bury mines";

		return true;
	}
}

class Andx_KAT1MineSpacingAction : Andx_KAT1MineLayerAction
{
	//------------------------------------------------------------------------------------------------
	override void PerformAction(IEntity pOwnerEntity, IEntity pUserEntity)
	{
		if (Replication.IsServer())
			m_Layer.NextSpacing();
	}

	//------------------------------------------------------------------------------------------------
	override bool GetActionNameScript(out string outName)
	{
		if (m_Layer)
			outName = string.Format("Change spacing (now %1 m)", m_Layer.GetSpacing());

		return true;
	}
}
