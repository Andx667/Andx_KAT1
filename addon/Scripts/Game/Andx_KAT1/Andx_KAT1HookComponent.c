[ComponentEditorProps(category: "Andx/KAT1", description: "Winch hook: is carried and attached to something solid")]
class Andx_KAT1HookComponentClass : Andx_CoreCarriedComponentClass
{
}

//! Hook on the winch cable. Attached to terrain or buildings it keeps its place, attached to a vehicle it moves along.
class Andx_KAT1HookComponent : Andx_CoreCarriedComponent
{
	[Attribute(defvalue: "", uiwidget: UIWidgets.ResourceNamePicker, desc: "One metre of cable", params: "et")]
	protected ResourceName m_sCablePrefab;

	[RplProp()]
	protected bool m_bAttached;

	[RplProp()]
	protected RplId m_TargetId = RplId.Invalid();

	[RplProp()]
	protected vector m_vTargetOffset;

	protected IEntity m_Cable;

	static const float REACH = 2;
	protected static const ref array<float> HEIGHTS = {0.9, 1.4, 0.5}; // metres above the feet: chest first, then boards of a truck, then bumpers
	protected static const float SPARE_LENGTH = 1; // metres the cable gives before the hook lets go

	//------------------------------------------------------------------------------------------------
	bool IsAttached()
	{
		return m_bAttached;
	}

	//------------------------------------------------------------------------------------------------
	//! Vehicle the hook is attached to, null for terrain and buildings
	IEntity GetTarget()
	{
		return Andx_CoreVehicle.FromId(m_TargetId);
	}

	//------------------------------------------------------------------------------------------------
	protected Andx_KAT1WinchComponent GetWinch()
	{
		IEntity vehicle = Andx_CoreVehicle.FromId(m_VehicleId);
		if (!vehicle)
			return null;

		return Andx_KAT1WinchComponent.Cast(vehicle.FindComponent(Andx_KAT1WinchComponent));
	}

	//------------------------------------------------------------------------------------------------
	override bool IsConnected()
	{
		Andx_KAT1WinchComponent winch = GetWinch();
		return winch && vector.Distance(winch.GetCableStart(), GetOwner().GetOrigin()) <= winch.GetCableLength();
	}

	//------------------------------------------------------------------------------------------------
	override void PickUp(IEntity user)
	{
		if (!CanPickUp(user))
			return;

		m_bAttached = false;
		m_TargetId = RplId.Invalid();
		super.PickUp(user);
	}

	//------------------------------------------------------------------------------------------------
	//! Server: attach to whatever the carrier stands in front of. Returns false if nothing that holds is in reach.
	bool Attach()
	{
		IEntity carrier = GetCarrier();
		if (!carrier)
			return false;

		vector transform[4];
		carrier.GetWorldTransform(transform);
		TraceParam trace = new TraceParam();
		trace.Flags = TraceFlags.WORLD | TraceFlags.ENTS;
		trace.Exclude = GetOwner();
		float hit = 1;
		foreach (float height : HEIGHTS)
		{
			trace.TraceEnt = null;
			trace.Start = transform[3] + Vector(0, height, 0);
			trace.End = trace.Start + transform[2] * REACH;
			hit = GetOwner().GetWorld().TraceMove(trace, IsSolid);
			if (hit < 1)
				break;
		}

		if (hit >= 1)
			return false;

		vector position = trace.Start + (trace.End - trace.Start) * hit;
		IEntity target = trace.TraceEnt;
		if (target)
			target = target.GetRootParent();

		if (target && Andx_CoreVehicle.ToId(target) == m_VehicleId)
			return false;

		// what can be pushed away does not hold the cable, only vehicles are followed
		bool isVehicle = Vehicle.Cast(target) != null;
		if (target && !isVehicle && target.GetPhysics() && target.GetPhysics().IsDynamic())
			return false;

		Andx_KAT1WinchComponent winch = GetWinch();
		if (!winch || vector.Distance(winch.GetCableStart(), position) > winch.GetCableLength())
			return false;

		m_TargetId = RplId.Invalid();
		if (isVehicle)
		{
			m_TargetId = Andx_CoreVehicle.ToId(target);
			m_vTargetOffset = target.CoordToLocal(position);
		}

		m_CarrierId = RplId.Invalid();
		m_vPosition = position;
		m_fYaw = carrier.GetYawPitchRoll()[0];
		m_bAttached = true;
		Replication.BumpMe();
		OnStateChanged();
		return true;
	}

	//------------------------------------------------------------------------------------------------
	override void Tick(IEntity owner)
	{
		super.Tick(owner);
		if (!owner)
			return;

		IEntity target = GetTarget();
		if (m_bAttached && target)
			Move(target.CoordToParent(m_vTargetOffset), m_fYaw);

		if (m_bAttached && Replication.IsServer() && !Holds())
			Release();

		if (RplSession.Mode() != RplMode.Dedicated)
			UpdateCable();
	}

	//------------------------------------------------------------------------------------------------
	//! Server: is the anchor still there and within reach of the cable?
	protected bool Holds()
	{
		if (m_TargetId.IsValid() && !GetTarget())
			return false;

		Andx_KAT1WinchComponent winch = GetWinch();
		return winch && vector.Distance(winch.GetCableStart(), GetOwner().GetOrigin()) <= winch.GetCableLength() + SPARE_LENGTH;
	}

	//------------------------------------------------------------------------------------------------
	//! Server: the hook falls to the ground
	protected void Release()
	{
		m_bAttached = false;
		m_TargetId = RplId.Invalid();
		Place(GetOwner().GetOrigin(), m_fYaw);
	}

	//------------------------------------------------------------------------------------------------
	//! One piece of cable, stretched from the winch to the hook. Only on this machine.
	protected void UpdateCable()
	{
		Andx_KAT1WinchComponent winch = GetWinch();
		if (!winch || m_sCablePrefab.IsEmpty())
			return;

		if (!m_Cable)
			m_Cable = GetGame().SpawnEntityPrefab(Resource.Load(m_sCablePrefab), GetOwner().GetWorld());

		vector start = winch.GetCableStart();
		vector direction = GetOwner().GetOrigin() - start;
		float length = direction.Length();
		if (!m_Cable || length < 0.05)
			return;

		vector transform[4];
		Math3D.DirectionAndUpMatrix(direction.Normalized(), vector.Up, transform);
		transform[2] = transform[2] * length;
		transform[3] = start;
		m_Cable.SetWorldTransform(transform);
		m_Cable.Update();
	}

	//------------------------------------------------------------------------------------------------
	override void OnDelete(IEntity owner)
	{
		if (m_Cable)
			SCR_EntityHelper.DeleteEntityAndChildren(m_Cable);

		super.OnDelete(owner);
	}
}

//! Action on the hook: attach it while carrying, take it otherwise.
class Andx_KAT1HookAction : ScriptedUserAction
{
	protected Andx_KAT1HookComponent m_Hook;

	//------------------------------------------------------------------------------------------------
	override void Init(IEntity pOwnerEntity, GenericComponent pManagerComponent)
	{
		m_Hook = Andx_KAT1HookComponent.Cast(pOwnerEntity.FindComponent(Andx_KAT1HookComponent));
	}

	//------------------------------------------------------------------------------------------------
	override bool CanBeShownScript(IEntity user)
	{
		return m_Hook && (!m_Hook.GetCarrier() || m_Hook.GetCarrier() == user);
	}

	//------------------------------------------------------------------------------------------------
	override bool CanBePerformedScript(IEntity user)
	{
		if (!CanBeShownScript(user))
			return false;

		if (!m_Hook.GetCarrier() && Andx_CoreCarriedComponent.IsCarrying(user))
		{
			SetCannotPerformReason(Andx_CoreCarriedComponent.HANDS_FULL);
			return false;
		}

		return true;
	}

	//------------------------------------------------------------------------------------------------
	//! With nothing in reach the hook is laid on the ground
	override void PerformAction(IEntity pOwnerEntity, IEntity pUserEntity)
	{
		if (!m_Hook || !Replication.IsServer())
			return;

		if (!m_Hook.GetCarrier())
			m_Hook.PickUp(pUserEntity);
		else if (m_Hook.GetCarrier() == pUserEntity && !m_Hook.Attach())
			m_Hook.PutDown();
	}

	//------------------------------------------------------------------------------------------------
	override bool GetActionNameScript(out string outName)
	{
		if (m_Hook && m_Hook.GetCarrier())
			outName = "Attach hook";
		else
			outName = "Take hook";

		return true;
	}
}
