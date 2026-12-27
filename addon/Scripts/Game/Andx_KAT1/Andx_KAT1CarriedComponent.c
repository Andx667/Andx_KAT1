class Andx_KAT1CarriedComponentClass : ScriptComponentClass
{
}

//! Something a soldier carries in front of them. While carried, every machine places it locally; when it is put down the server sends the final position.
class Andx_KAT1CarriedComponent : ScriptComponent
{
	[RplProp(onRplName: "OnStateChanged")]
	protected RplId m_VehicleId = RplId.Invalid();

	[RplProp(onRplName: "OnStateChanged")]
	protected RplId m_CarrierId = RplId.Invalid();

	[RplProp(onRplName: "OnStateChanged")]
	protected vector m_vPosition;

	[RplProp(onRplName: "OnStateChanged")]
	protected float m_fYaw;

	static const string HANDS_FULL = "You are already carrying something";
	protected static const float NODE_STEP = 5; // metres

	protected static ref array<Andx_KAT1CarriedComponent> s_aItems = {}; // all of them on this machine

	protected vector m_vNode; // where the replication believes the item to be, server only

	//------------------------------------------------------------------------------------------------
	//! Server
	void Setup(RplId vehicle, vector position, float yaw)
	{
		m_VehicleId = vehicle;
		Place(position, yaw);
	}

	//------------------------------------------------------------------------------------------------
	static IEntity FromId(RplId id)
	{
		if (!id.IsValid())
			return null;

		RplComponent rpl = RplComponent.Cast(Replication.FindItem(id));
		if (!rpl)
			return null;

		return rpl.GetEntity();
	}

	//------------------------------------------------------------------------------------------------
	static RplId ToId(IEntity entity)
	{
		if (!entity)
			return RplId.Invalid();

		RplComponent rpl = RplComponent.Cast(entity.FindComponent(RplComponent));
		if (!rpl)
			return RplId.Invalid();

		return rpl.Id();
	}

	//------------------------------------------------------------------------------------------------
	IEntity GetCarrier()
	{
		return FromId(m_CarrierId);
	}

	//------------------------------------------------------------------------------------------------
	//! Is this soldier carrying one of the items? Works on every machine
	static bool IsCarrying(IEntity user)
	{
		foreach (Andx_KAT1CarriedComponent item : s_aItems)
		{
			if (item && user && item.GetCarrier() == user)
				return true;
		}

		return false;
	}

	//------------------------------------------------------------------------------------------------
	bool CanPickUp(IEntity user)
	{
		return !m_CarrierId.IsValid() && !IsCarrying(user);
	}

	//------------------------------------------------------------------------------------------------
	//! Server
	void PickUp(IEntity user)
	{
		if (!CanPickUp(user))
			return;

		m_CarrierId = ToId(user);
		Replication.BumpMe();
	}

	//------------------------------------------------------------------------------------------------
	//! Server
	void PutDown()
	{
		m_CarrierId = RplId.Invalid();
		Place(GetOwner().GetOrigin(), GetOwner().GetYawPitchRoll()[0]);
	}

	//------------------------------------------------------------------------------------------------
	//! Server: put the item on the ground below the position
	protected void Place(vector position, float yaw)
	{
		m_vPosition = Ground(position);
		m_fYaw = yaw;
		Replication.BumpMe();
		OnStateChanged();
		MoveNode();
	}

	//------------------------------------------------------------------------------------------------
	//! Server: the item has no movement component, so the replication has to be told where it is now.
	//! Otherwise it stays where it was picked up, and disappears for players who are far from there
	protected void MoveNode()
	{
		RplComponent rpl = RplComponent.Cast(GetOwner().FindComponent(RplComponent));
		if (rpl)
			rpl.ForceNodeMovement(m_vNode);

		m_vNode = GetOwner().GetOrigin();
	}

	//------------------------------------------------------------------------------------------------
	protected void OnStateChanged()
	{
		if (!m_CarrierId.IsValid() && m_vPosition != vector.Zero)
			Move(m_vPosition, m_fYaw);
	}

	//------------------------------------------------------------------------------------------------
	protected void Move(vector position, float yaw)
	{
		vector transform[4];
		Math3D.AnglesToMatrix(Vector(yaw, 0, 0), transform);
		transform[3] = position;
		GetOwner().SetWorldTransform(transform);
		GetOwner().Update();
	}

	//------------------------------------------------------------------------------------------------
	//! Floor or terrain below a point, also inside buildings. Vehicles do not count, they drive away
	protected vector Ground(vector position)
	{
		TraceParam trace = new TraceParam();
		trace.Start = position + "0 1 0";
		trace.End = position - "0 4 0";
		trace.Flags = TraceFlags.WORLD | TraceFlags.ENTS;

		trace.Exclude = GetOwner();
		float hit = GetOwner().GetWorld().TraceMove(trace, IsGround);
		return trace.Start + (trace.End - trace.Start) * hit;
	}

	//------------------------------------------------------------------------------------------------
	//! Filter for traces: soldiers, dead or alive, and loose items are neither ground nor anchor. Vehicles of the game are items as well
	protected bool IsSolid(notnull IEntity entity, vector start = "0 0 0", vector dir = "0 0 0")
	{
		IEntity check = entity;
		while (check)
		{
			if (Vehicle.Cast(check))
				return true;

			if (ChimeraCharacter.Cast(check) || check.FindComponent(InventoryItemComponent) || check.FindComponent(Andx_KAT1CarriedComponent))
				return false;

			check = check.GetParent();
		}

		return true;
	}

	//------------------------------------------------------------------------------------------------
	protected bool IsGround(notnull IEntity entity, vector start = "0 0 0", vector dir = "0 0 0")
	{
		return !Vehicle.Cast(entity.GetRootParent()) && IsSolid(entity);
	}

	//------------------------------------------------------------------------------------------------
	//! Is the item still within reach of its cable?
	bool IsConnected()
	{
		return true;
	}

	//------------------------------------------------------------------------------------------------
	//! Right, up and forward of the carrier's feet
	protected vector GetCarryOffset()
	{
		return "0 0.15 0.9";
	}

	//------------------------------------------------------------------------------------------------
	protected bool MustDrop(IEntity carrier)
	{
		ChimeraCharacter character = ChimeraCharacter.Cast(carrier);
		if (!character || character.IsInVehicle())
			return true;

		CharacterControllerComponent controller = character.GetCharacterController();
		return !controller || controller.IsDead() || !IsConnected();
	}

	//------------------------------------------------------------------------------------------------
	override void OnPostInit(IEntity owner)
	{
		super.OnPostInit(owner);

		if (!GetGame().InPlayMode())
			return;

		m_vNode = owner.GetOrigin();
		s_aItems.Insert(this);
		GetGame().GetCallqueue().CallLater(Tick, 0, true, owner);
	}

	//------------------------------------------------------------------------------------------------
	override void OnDelete(IEntity owner)
	{
		s_aItems.RemoveItem(this);
		if (GetGame() && GetGame().GetCallqueue())
			GetGame().GetCallqueue().Remove(Tick);

		super.OnDelete(owner);
	}

	//------------------------------------------------------------------------------------------------
	//! By timer, not EOnFrame: the engine does not call that on clients for things they do not simulate
	protected void Tick(IEntity owner)
	{
		if (!owner)
			return;

		if (m_CarrierId.IsValid())
		{
			IEntity carrier = GetCarrier();
			if (carrier)
			{
				vector transform[4];
				carrier.GetWorldTransform(transform);
				Move(GetCarryOffset().Multiply4(transform), carrier.GetYawPitchRoll()[0]);
			}

			if (Replication.IsServer() && MustDrop(carrier))
				PutDown();
		}

		if (Replication.IsServer() && vector.Distance(owner.GetOrigin(), m_vNode) > NODE_STEP)
			MoveNode();
	}
}
