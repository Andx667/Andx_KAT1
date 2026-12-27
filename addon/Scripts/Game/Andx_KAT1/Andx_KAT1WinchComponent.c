[ComponentEditorProps(category: "Andx/KAT1", description: "Winch with a cable end at the front and one at the rear: carry the hook to something solid and pull the vehicle there")]
class Andx_KAT1WinchComponentClass : ScriptComponentClass
{
}

//! Vehicle side of the winch. The machine that simulates the vehicle applies the pull.
class Andx_KAT1WinchComponent : ScriptComponent
{
	[Attribute(defvalue: "", uiwidget: UIWidgets.ResourceNamePicker, desc: "Hook", params: "et")]
	protected ResourceName m_sHookPrefab;

	[Attribute(defvalue: "0.55 0.9 3.6", uiwidget: UIWidgets.Coords, desc: "Where the cable leaves the truck at the front")]
	protected vector m_vFrontEnd;

	[Attribute(defvalue: "0.56 1.17 -4.1", uiwidget: UIWidgets.Coords, desc: "Where the cable leaves the truck at the rear")]
	protected vector m_vRearEnd;

	[Attribute(defvalue: "40", desc: "Cable length in metres (rating plate)")]
	protected float m_fCableLength;

	[Attribute(defvalue: "49000", desc: "Pull in newtons with all the rope on the drum (rating plate, outer layer)")]
	protected float m_fForceWound;

	[Attribute(defvalue: "61000", desc: "Pull in newtons with the rope pulled out (rating plate, first layer)")]
	protected float m_fForceUnwound;

	[Attribute(defvalue: "0.4", desc: "Winding speed in metres per second (estimate)")]
	protected float m_fSpeed;

	[RplProp()]
	protected RplId m_HookId = RplId.Invalid();

	[RplProp()]
	protected bool m_bPulling;

	[RplProp()]
	protected bool m_bRear; // which end is in use

	static const float STOP_DISTANCE = 2.2;

	//------------------------------------------------------------------------------------------------
	Andx_KAT1HookComponent GetHook()
	{
		IEntity hook = Andx_KAT1CarriedComponent.FromId(m_HookId);
		if (!hook)
			return null;

		return Andx_KAT1HookComponent.Cast(hook.FindComponent(Andx_KAT1HookComponent));
	}

	protected IEntity m_Released; // vehicle whose brakes the winch holds open

	//------------------------------------------------------------------------------------------------
	bool IsPulling()
	{
		return m_bPulling;
	}

	//------------------------------------------------------------------------------------------------
	float GetCableLength()
	{
		return m_fCableLength;
	}

	//------------------------------------------------------------------------------------------------
	vector GetCableStart()
	{
		if (m_bRear)
			return GetOwner().CoordToParent(m_vRearEnd);

		return GetOwner().CoordToParent(m_vFrontEnd);
	}

	//------------------------------------------------------------------------------------------------
	//! Is the pulled out cable the one at the rear?
	bool IsRear()
	{
		return m_bRear;
	}

	//------------------------------------------------------------------------------------------------
	//! Server: give the hook to a soldier
	void TakeHook(IEntity user, bool rear)
	{
		if (GetHook() || m_sHookPrefab.IsEmpty() || Andx_KAT1CarriedComponent.IsCarrying(user))
			return;

		Resource prefab = Resource.Load(m_sHookPrefab);
		RplComponent rpl = RplComponent.Cast(GetOwner().FindComponent(RplComponent));
		if (!prefab.IsValid() || !rpl)
			return;

		m_bRear = rear;
		EntitySpawnParams params = new EntitySpawnParams();
		params.TransformMode = ETransformMode.WORLD;
		params.Transform[3] = GetCableStart();
		IEntity hook = GetGame().SpawnEntityPrefab(prefab, GetGame().GetWorld(), params);
		if (!hook)
			return;

		Andx_KAT1HookComponent component = Andx_KAT1HookComponent.Cast(hook.FindComponent(Andx_KAT1HookComponent));
		component.Setup(rpl.Id(), GetCableStart(), 0);
		component.PickUp(user);
		m_HookId = Andx_KAT1CarriedComponent.ToId(hook);
		Replication.BumpMe();
	}

	//------------------------------------------------------------------------------------------------
	//! Server
	void StowHook()
	{
		Andx_KAT1HookComponent hook = GetHook();
		if (hook)
			RplComponent.DeleteRplEntity(hook.GetOwner(), false);

		m_HookId = RplId.Invalid();
		m_bPulling = false;
		Replication.BumpMe();
	}

	//------------------------------------------------------------------------------------------------
	//! Server
	void SetPulling(bool pulling)
	{
		Andx_KAT1HookComponent hook = GetHook();
		m_bPulling = pulling && hook && hook.IsAttached();
		Replication.BumpMe();
	}

	//------------------------------------------------------------------------------------------------
	override void OnPostInit(IEntity owner)
	{
		super.OnPostInit(owner);

		if (GetGame().InPlayMode())
			SetEventMask(owner, EntityEvent.FIXEDFRAME);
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
		if (!m_bPulling)
		{
			ApplyBrakes();
			return;
		}

		Andx_KAT1HookComponent hook = GetHook();
		if (!hook || !hook.IsAttached() || Andx_KAT1PartComponent.IsWreck(owner))
		{
			if (Replication.IsServer())
				SetPulling(false);

			return;
		}

		vector start = GetCableStart();
		vector end = hook.GetOwner().GetOrigin();
		vector direction = end - start;
		float distance = direction.Length();
		if (distance < STOP_DISTANCE)
		{
			if (Replication.IsServer())
				SetPulling(false);

			return;
		}

		direction = direction.Normalized();
		IEntity target = hook.GetTarget();
		vector speed = SpeedAt(owner, start);
		if (target)
			speed = speed - SpeedAt(target, end);

		// the game brakes every car that stands still. Its own handbrake decides which of two vehicles moves
		if (target && IsHandbrakeSet(owner))
			ReleaseBrakes(target);
		else
			ReleaseBrakes(owner);

		// full pull while standing, less and less as the winding speed is reached
		float strength = Math.Lerp(m_fForceWound, m_fForceUnwound, Math.Clamp(distance / m_fCableLength, 0, 1));
		float force = strength * Math.Clamp((m_fSpeed - vector.Dot(speed, direction)) / m_fSpeed, 0, 1);
		Pull(owner, start, direction * force * timeSlice);
		if (target)
			Pull(target, end, direction * -force * timeSlice);
	}

	//------------------------------------------------------------------------------------------------
	//! The handbrake the driver has set, not the one the game uses by itself
	protected static bool IsHandbrakeSet(IEntity vehicle)
	{
		BaseVehicleNodeComponent node = BaseVehicleNodeComponent.Cast(vehicle.FindComponent(BaseVehicleNodeComponent));
		if (!node)
			return false;

		CarControllerComponent controller = CarControllerComponent.Cast(node.FindComponent(CarControllerComponent));
		return controller && controller.GetPersistentHandBrake();
	}

	//------------------------------------------------------------------------------------------------
	protected void ReleaseBrakes(IEntity vehicle)
	{
		if (m_Released != vehicle)
			ApplyBrakes();

		m_Released = vehicle;
		VehicleWheeledSimulation simulation = VehicleWheeledSimulation.Cast(vehicle.FindComponent(VehicleWheeledSimulation));
		if (simulation && simulation.IsValid() && IsSimulatedHere(vehicle))
			simulation.SetBreak(0, false);
	}

	//------------------------------------------------------------------------------------------------
	//! After winding: a handbrake that was set holds the vehicle again, otherwise it would roll away
	protected void ApplyBrakes()
	{
		if (!m_Released)
			return;

		VehicleWheeledSimulation simulation = VehicleWheeledSimulation.Cast(m_Released.FindComponent(VehicleWheeledSimulation));
		if (simulation && simulation.IsValid() && IsSimulatedHere(m_Released) && IsHandbrakeSet(m_Released))
			simulation.SetBreak(0, true);

		m_Released = null;
	}

	//------------------------------------------------------------------------------------------------
	protected static vector SpeedAt(IEntity entity, vector position)
	{
		Physics physics = entity.GetPhysics();
		if (!physics || !physics.IsDynamic())
			return vector.Zero;

		return physics.GetVelocityAt(position);
	}

	//------------------------------------------------------------------------------------------------
	protected static void Pull(IEntity entity, vector position, vector impulse)
	{
		Physics physics = entity.GetPhysics();
		if (!physics || !physics.IsDynamic() || !IsSimulatedHere(entity))
			return;

		physics.SetActive(ActiveState.ACTIVE);
		physics.ApplyImpulseAt(position, impulse);
	}

	//------------------------------------------------------------------------------------------------
	override void OnDelete(IEntity owner)
	{
		if (Replication.IsServer())
		{
			Andx_KAT1HookComponent hook = GetHook();
			if (hook)
				RplComponent.DeleteRplEntity(hook.GetOwner(), false);
		}

		super.OnDelete(owner);
	}
}

//! Action at one end of the cable: take the hook or stow it. Only one end can be out.
class Andx_KAT1WinchHookAction : ScriptedUserAction
{
	[Attribute(defvalue: "0", uiwidget: UIWidgets.CheckBox, desc: "Cable at the rear")]
	protected bool m_bRear;

	protected Andx_KAT1WinchComponent m_Winch;

	//------------------------------------------------------------------------------------------------
	override void Init(IEntity pOwnerEntity, GenericComponent pManagerComponent)
	{
		m_Winch = Andx_KAT1WinchComponent.Cast(pOwnerEntity.FindComponent(Andx_KAT1WinchComponent));
	}

	//------------------------------------------------------------------------------------------------
	override bool CanBePerformedScript(IEntity user)
	{
		if (!m_Winch || m_Winch.IsPulling())
			return false;

		if (!m_Winch.GetHook() && Andx_KAT1CarriedComponent.IsCarrying(user))
		{
			SetCannotPerformReason(Andx_KAT1CarriedComponent.HANDS_FULL);
			return false;
		}

		return true;
	}

	//------------------------------------------------------------------------------------------------
	//! Not through the windscreen
	override bool CanBeShownScript(IEntity user)
	{
		ChimeraCharacter character = ChimeraCharacter.Cast(user);
		if (!m_Winch || !character || character.IsInVehicle())
			return false;

		return (!m_Winch.GetHook() || m_Winch.IsRear() == m_bRear) && !Andx_KAT1PartComponent.IsWreck(GetOwner());
	}

	//------------------------------------------------------------------------------------------------
	override void PerformAction(IEntity pOwnerEntity, IEntity pUserEntity)
	{
		if (!m_Winch || !Replication.IsServer())
			return;

		if (m_Winch.GetHook())
			m_Winch.StowHook();
		else
			m_Winch.TakeHook(pUserEntity, m_bRear);
	}

	//------------------------------------------------------------------------------------------------
	override bool GetActionNameScript(out string outName)
	{
		if (m_Winch && m_Winch.GetHook())
			outName = "Stow winch hook";
		else
			outName = "Take winch hook";

		return true;
	}
}

//! Action at both ends and for the driver: start or stop winding.
class Andx_KAT1WinchPullAction : ScriptedUserAction
{
	protected Andx_KAT1WinchComponent m_Winch;

	//------------------------------------------------------------------------------------------------
	override void Init(IEntity pOwnerEntity, GenericComponent pManagerComponent)
	{
		m_Winch = Andx_KAT1WinchComponent.Cast(pOwnerEntity.FindComponent(Andx_KAT1WinchComponent));
	}

	//------------------------------------------------------------------------------------------------
	override bool CanBeShownScript(IEntity user)
	{
		return m_Winch && m_Winch.GetHook() && m_Winch.GetHook().IsAttached() && !Andx_KAT1PartComponent.IsWreck(GetOwner());
	}

	//------------------------------------------------------------------------------------------------
	override bool CanBePerformedScript(IEntity user)
	{
		return CanBeShownScript(user);
	}

	//------------------------------------------------------------------------------------------------
	override void PerformAction(IEntity pOwnerEntity, IEntity pUserEntity)
	{
		if (m_Winch && Replication.IsServer())
			m_Winch.SetPulling(!m_Winch.IsPulling());
	}

	//------------------------------------------------------------------------------------------------
	override bool GetActionNameScript(out string outName)
	{
		if (m_Winch && m_Winch.IsPulling())
			outName = "Stop winch";
		else
			outName = "Winch in";

		return true;
	}
}
