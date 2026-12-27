[ComponentEditorProps(category: "Andx/KAT1", description: "Trailer that can be hitched to a truck with a coupling")]
class Andx_KAT1TrailerComponentClass : ScriptComponentClass
{
}

//! Trailer. The server decides what it is coupled to and gives it to the machine that simulates the truck; there a ball joint holds both together.
class Andx_KAT1TrailerComponent : ScriptComponent
{
	[Attribute(defvalue: "0 1.08 2.98", uiwidget: UIWidgets.Coords, desc: "Middle of the eye of the drawbar")]
	protected vector m_vEye;

	[Attribute(defvalue: "3", desc: "How far the eye may be from the coupling, in metres: the crew pulls the trailer over by hand")]
	protected float m_fReach;

	[Attribute(defvalue: "2", desc: "First of the small wheels below the drawbar, which stand for the support wheel. They slide, so that they never steer or brake")]
	protected int m_iSupportWheel;

	[RplProp(onRplName: "OnCoupledChanged")]
	protected RplId m_TruckId = RplId.Invalid();

	protected static ref array<Andx_KAT1TrailerComponent> s_aAll = {};
	protected static const float TOLERANCE = 0.4; // metres that may be left when the trailer cannot be pulled any closer
	protected static const float CLOSE = 0.03;
	protected static const float PULL_SPEED = 1.2; // metres per second
	protected static const float PATIENCE = 6; // seconds
	protected static const float INTERVAL = 0.25;
	protected static const float MAX_ANGLE = 50; // degrees between truck and trailer before their corners would touch

	protected PhysicsJoint m_Joint;
	protected IEntity m_JointTruck;
	protected float m_fTimer;
	protected float m_fPull;
	protected VehicleWheeledSimulation m_Simulation;
	protected CarControllerComponent m_Controller;
	protected SignalsManagerComponent m_Signals;
	protected BaseLightManagerComponent m_Lights;
	protected int m_iSupportSignal = -1;

	//------------------------------------------------------------------------------------------------
	//! Trailer behind this truck, if it has one
	static Andx_KAT1TrailerComponent FindBehind(notnull IEntity truck)
	{
		RplId id = Andx_KAT1CarriedComponent.ToId(truck);
		foreach (Andx_KAT1TrailerComponent trailer : s_aAll)
		{
			if (trailer && trailer.IsCoupled() && trailer.m_TruckId == id)
				return trailer;
		}

		return null;
	}

	//------------------------------------------------------------------------------------------------
	bool IsCoupled()
	{
		return m_TruckId.IsValid();
	}

	//------------------------------------------------------------------------------------------------
	IEntity GetTruck()
	{
		return Andx_KAT1CarriedComponent.FromId(m_TruckId);
	}

	//------------------------------------------------------------------------------------------------
	vector GetEyePosition()
	{
		return GetOwner().CoordToParent(m_vEye);
	}

	//------------------------------------------------------------------------------------------------
	Andx_KAT1HitchComponent FindHitch()
	{
		return Andx_KAT1HitchComponent.FindNear(GetEyePosition(), GetOwner().GetOrigin(), m_fReach);
	}

	//------------------------------------------------------------------------------------------------
	//! Server
	void Couple(notnull IEntity truck)
	{
		m_TruckId = Andx_KAT1CarriedComponent.ToId(truck);
		m_fTimer = 0;
		OnCoupledChanged();
		Replication.BumpMe();
	}

	//------------------------------------------------------------------------------------------------
	//! Server
	void Uncouple()
	{
		if (!IsCoupled())
			return;

		m_TruckId = RplId.Invalid();
		RplComponent rpl = RplComponent.Cast(GetOwner().FindComponent(RplComponent));
		if (rpl && !rpl.IsOwner())
			rpl.Give(RplIdentity.Local());

		OnCoupledChanged();
		Replication.BumpMe();
	}

	//------------------------------------------------------------------------------------------------
	protected void OnCoupledChanged()
	{
		if (m_Signals && m_iSupportSignal >= 0)
			m_Signals.SetSignalValue(m_iSupportSignal, !IsCoupled());

		if (!IsCoupled())
			Release();
	}

	//------------------------------------------------------------------------------------------------
	protected void Release()
	{
		if (m_Joint)
			m_Joint.Destroy();

		m_Joint = null;
		m_JointTruck = null;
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
		s_aAll.Insert(this);
		m_Simulation = VehicleWheeledSimulation.Cast(owner.FindComponent(VehicleWheeledSimulation));
		BaseVehicleNodeComponent node = BaseVehicleNodeComponent.Cast(owner.FindComponent(BaseVehicleNodeComponent));
		if (node)
			m_Controller = CarControllerComponent.Cast(node.FindComponent(CarControllerComponent));

		m_Lights = BaseLightManagerComponent.Cast(owner.FindComponent(BaseLightManagerComponent));
		m_Signals = SignalsManagerComponent.Cast(owner.FindComponent(SignalsManagerComponent));
		if (m_Signals)
			m_iSupportSignal = m_Signals.AddOrFindSignal("KAT1_Support");

		LockDriver(owner);
		OnCoupledChanged();
	}

	//------------------------------------------------------------------------------------------------
	//! The engine wants every car to have a driver's seat. Nobody may use this one, soldiers of the computer included
	protected void LockDriver(IEntity owner)
	{
		BaseCompartmentManagerComponent manager = BaseCompartmentManagerComponent.Cast(owner.FindComponent(BaseCompartmentManagerComponent));
		if (!manager)
			return;

		array<BaseCompartmentSlot> slots = {};
		manager.GetCompartments(slots);
		foreach (BaseCompartmentSlot slot : slots)
		{
			if (PilotCompartmentSlot.Cast(slot))
				slot.SetCompartmentAccessible(false);
		}
	}

	//------------------------------------------------------------------------------------------------
	//! The driver's machine and always the server too: it repeats the drive with the driver's inputs and corrects what differs
	protected static bool IsSimulatedHere(IEntity entity)
	{
		if (Replication.IsServer())
			return true;

		RplComponent rpl = RplComponent.Cast(entity.FindComponent(RplComponent));
		return !rpl || rpl.IsOwner();
	}

	//------------------------------------------------------------------------------------------------
	override void EOnFixedFrame(IEntity owner, float timeSlice)
	{
		m_fTimer -= timeSlice;
		bool due = m_fTimer <= 0;
		if (due)
			m_fTimer = INTERVAL;

		if (due && Replication.IsServer())
			Watch(owner);

		if (!m_Simulation || !m_Simulation.IsValid() || !IsSimulatedHere(owner))
		{
			Release();
			return;
		}

		for (int wheel = m_iSupportWheel, count = m_Simulation.WheelCount(); wheel < count; wheel++)
		{
			m_Simulation.WheelTyreSetLateralFrictionState(wheel, 0.01);
			m_Simulation.WheelTyreSetLongitudinalFrictionState(wheel, 0.01);
		}

		IEntity truck = GetTruck();
		if (!truck || !IsSimulatedHere(truck))
		{
			Release();
			Brake(1, true);
			return;
		}

		if (!m_Joint || m_JointTruck != truck)
		{
			Join(owner, truck, timeSlice);
			return;
		}

		VehicleWheeledSimulation simulation = VehicleWheeledSimulation.Cast(truck.FindComponent(VehicleWheeledSimulation));
		if (simulation && simulation.IsValid())
			Brake(simulation.GetBrake(), simulation.IsHandbrakeOn());

		Physics physics = owner.GetPhysics();
		if (physics && !physics.IsActive() && truck.GetPhysics() && truck.GetPhysics().IsActive())
			physics.SetActive(ActiveState.ACTIVE);

		LimitAngle(owner, truck);
	}

	//------------------------------------------------------------------------------------------------
	//! Coupled bodies do not collide with each other. Without this the trailer would fold into the truck in reverse
	protected void LimitAngle(IEntity owner, IEntity truck)
	{
		vector up = truck.GetWorldTransformAxis(1);
		vector ahead = truck.GetWorldTransformAxis(2);
		vector forward = owner.GetWorldTransformAxis(2);
		forward = (forward - up * vector.Dot(forward, up)).Normalized();
		float excess = Math.Acos(Math.Clamp(vector.Dot(forward, ahead), -1, 1)) - MAX_ANGLE * Math.DEG2RAD;
		if (excess <= 0)
			return;

		// axis that turns the trailer back behind the truck
		vector axis = up;
		if (vector.Dot(SCR_Math3D.Cross(forward, ahead), up) < 0)
			axis = -up;

		Physics physics = owner.GetPhysics();
		Physics truckPhysics = truck.GetPhysics();
		vector turn = physics.GetAngularVelocity();
		float missing = Math.Min(excess * 3, 0.6) - vector.Dot(turn - truckPhysics.GetAngularVelocity(), axis);
		if (missing <= 0)
			return;

		turn += axis * missing;
		vector eye = GetEyePosition();
		physics.SetAngularVelocity(turn);
		physics.SetVelocity(truckPhysics.GetVelocityAt(eye) + SCR_Math3D.Cross(turn, owner.CoordToParent(physics.GetCenterOfMass()) - eye));
	}

	//------------------------------------------------------------------------------------------------
	protected void Brake(float strength, bool handbrake)
	{
		if (m_Controller && m_Controller.GetPersistentHandBrake() != handbrake)
			m_Controller.SetPersistentHandBrake(handbrake);

		m_Simulation.SetBreak(strength, handbrake);
	}

	//------------------------------------------------------------------------------------------------
	//! Server: end the connection when the truck is gone, keep trailer and truck on the same machine, copy the lights
	protected void Watch(IEntity owner)
	{
		if (!IsCoupled())
			return;

		IEntity truck = GetTruck();
		if (!truck || Andx_KAT1PartComponent.IsWreck(truck) || Andx_KAT1PartComponent.IsWreck(owner))
		{
			Uncouple();
			SetLights(null);
			return;
		}

		RplComponent mine = RplComponent.Cast(owner.FindComponent(RplComponent));
		RplComponent its = RplComponent.Cast(truck.FindComponent(RplComponent));
		if (mine && its)
		{
			RplIdentity wanted = Replication.FindOwner(its.Id());
			if (Replication.FindOwner(mine.Id()) != wanted)
				mine.Give(wanted);
		}

		SetLights(BaseLightManagerComponent.Cast(truck.FindComponent(BaseLightManagerComponent)));
	}

	//------------------------------------------------------------------------------------------------
	//! Tail lamps, brake lamps and indicators do what those of the truck do
	protected void SetLights(BaseLightManagerComponent truck)
	{
		if (!m_Lights)
			return;

		Copy(truck, ELightType.Head, ELightType.Rear);
		Copy(truck, ELightType.Brake, ELightType.Brake);
		Copy(truck, ELightType.Hazard, ELightType.Hazard);
		Copy(truck, ELightType.Hazard, ELightType.Hazard, 0);
		Copy(truck, ELightType.Hazard, ELightType.Hazard, 1);
	}

	//------------------------------------------------------------------------------------------------
	protected void Copy(BaseLightManagerComponent truck, ELightType from, ELightType to, int side = -1)
	{
		bool on = truck && truck.GetLightsState(from, side);
		if (m_Lights.GetLightsState(to, side) != on)
			m_Lights.SetLightsState(to, on, side);
	}

	//------------------------------------------------------------------------------------------------
	//! Machine that simulates both: roll the eye to the coupling and join them. The axle stays where it is as far as possible.
	//! Moved by speed, not by a jump, so nobody sees it leap.
	protected void Join(IEntity owner, IEntity truck, float timeSlice)
	{
		Andx_KAT1HitchComponent hitch = Andx_KAT1HitchComponent.Cast(truck.FindComponent(Andx_KAT1HitchComponent));
		Physics physics = owner.GetPhysics();
		Physics truckPhysics = truck.GetPhysics();
		if (!hitch || !physics || !truckPhysics || !physics.IsDynamic() || !truckPhysics.IsDynamic())
			return;

		if (m_JointTruck != truck)
		{
			Release();
			m_JointTruck = truck;
			m_fPull = 0;
		}

		m_fPull += timeSlice;
		vector gap = hitch.GetWorldPosition() - GetEyePosition();
		if (gap.Length() > CLOSE && m_fPull < PATIENCE)
		{
			Brake(0, false);
			vector forward = owner.GetWorldTransformAxis(2);
			vector wanted = (hitch.GetWorldPosition() - owner.CoordToParent(Vector(0, m_vEye[1], 0))).Normalized();
			vector pull = gap * 4;
			if (pull.Length() > PULL_SPEED)
				pull = pull.Normalized() * PULL_SPEED;

			// turning moves the eye as well, so only the part along the drawbar is left for the axle
			physics.SetActive(ActiveState.ACTIVE);
			physics.SetAngularVelocity(SCR_Math3D.Cross(forward, wanted) * 4);
			physics.SetVelocity(truckPhysics.GetVelocityAt(hitch.GetWorldPosition()) + forward * vector.Dot(pull, forward) + vector.Up * pull[1]);
			return;
		}

		if (gap.Length() > TOLERANCE)
		{
			// something is in the way
			if (Replication.IsServer())
				Uncouple();

			return;
		}

		// the joint counts from the centres of mass
		m_Joint = PhysicsJoint.CreateBallSocket(truck, owner, hitch.GetPosition() - truckPhysics.GetCenterOfMass(), m_vEye - physics.GetCenterOfMass(), true);
		physics.SetActive(ActiveState.ACTIVE);
		truckPhysics.SetActive(ActiveState.ACTIVE);
	}

	//------------------------------------------------------------------------------------------------
	//! Distance between eye and coupling, for tests
	float GetGap()
	{
		IEntity truck = GetTruck();
		if (!truck)
			return -1;

		return vector.Distance(GetEyePosition(), Andx_KAT1HitchComponent.Cast(truck.FindComponent(Andx_KAT1HitchComponent)).GetWorldPosition());
	}

	//------------------------------------------------------------------------------------------------
	override void OnDelete(IEntity owner)
	{
		Release();
		s_aAll.RemoveItem(this);
		super.OnDelete(owner);
	}
}

//! Action at the drawbar
class Andx_KAT1CoupleAction : ScriptedUserAction
{
	protected Andx_KAT1TrailerComponent m_Trailer;

	//------------------------------------------------------------------------------------------------
	override void Init(IEntity pOwnerEntity, GenericComponent pManagerComponent)
	{
		m_Trailer = Andx_KAT1TrailerComponent.Cast(pOwnerEntity.FindComponent(Andx_KAT1TrailerComponent));
	}

	//------------------------------------------------------------------------------------------------
	override bool CanBeShownScript(IEntity user)
	{
		ChimeraCharacter character = ChimeraCharacter.Cast(user);
		return m_Trailer && character && !character.IsInVehicle() && !Andx_KAT1PartComponent.IsWreck(GetOwner());
	}

	//------------------------------------------------------------------------------------------------
	override bool CanBePerformedScript(IEntity user)
	{
		if (!m_Trailer)
			return false;

		IEntity truck = m_Trailer.GetTruck();
		if (m_Trailer.IsCoupled())
		{
			if (!truck || !truck.GetPhysics() || truck.GetPhysics().GetVelocity().Length() < 1)
				return true;

			SetCannotPerformReason("Truck is moving");
			return false;
		}

		if (m_Trailer.FindHitch())
			return true;

		SetCannotPerformReason("Back a KAT1 up to the drawbar");
		return false;
	}

	//------------------------------------------------------------------------------------------------
	override void PerformAction(IEntity pOwnerEntity, IEntity pUserEntity)
	{
		if (!m_Trailer || !Replication.IsServer())
			return;

		if (m_Trailer.IsCoupled())
		{
			m_Trailer.Uncouple();
			return;
		}

		Andx_KAT1HitchComponent hitch = m_Trailer.FindHitch();
		if (hitch)
			m_Trailer.Couple(hitch.GetOwner());
	}

	//------------------------------------------------------------------------------------------------
	override bool GetActionNameScript(out string outName)
	{
		if (m_Trailer && m_Trailer.IsCoupled())
			outName = "Uncouple trailer";
		else
			outName = "Couple trailer";

		return true;
	}
}
