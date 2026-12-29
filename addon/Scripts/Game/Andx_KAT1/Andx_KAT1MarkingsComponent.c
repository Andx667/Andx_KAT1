enum Andx_EKAT1Symbol
{
	None,
	Frame,
	Transport,
	Supply,
	Signals,
	Engineers,
	Infantry,
	MechInfantry,
	Armour,
	Recon,
	Artillery,
	AirDefence,
	Medical,
	Headquarters,
	Maintenance,
	FDGOUltras
}

enum Andx_EKAT1Echelon
{
	None,
	Squad,
	Section,
	Platoon,
	Company,
	Battalion,
	Regiment
}

enum Andx_EKAT1LoadClass
{
	None = 0,
	Class15 = 15,
	Class20 = 20,
	Class25 = 25
}

[ComponentEditorProps(category: "Andx/KAT1", description: "Number plate, load class and tactical sign, editable per vehicle in the World Editor")]
class Andx_KAT1MarkingsComponentClass : ScriptComponentClass
{
}

//! Every character is its own small surface on the vehicle; this component gives each one the matching material.
class Andx_KAT1MarkingsComponent : ScriptComponent
{
	[Attribute(defvalue: "201955", uiwidget: UIWidgets.EditBox, desc: "Six digits after 'Y-', spaces are ignored", category: "Number plate")]
	protected string m_sPlateNumber;

	[Attribute(defvalue: "0", uiwidget: UIWidgets.CheckBox, desc: "Both plates are covered with olive tape", category: "Number plate"), RplProp(onRplName: "OnTapedChanged")]
	protected bool m_bPlateTaped;

	[Attribute(defvalue: "", uiwidget: UIWidgets.ResourceNamePicker, desc: "Material of a plate covered with tape", params: "emat", category: "Number plate")]
	protected ResourceName m_sTape;

	[Attribute(defvalue: "2", uiwidget: UIWidgets.ComboBox, desc: "Symbol in the frame", enumType: Andx_EKAT1Symbol, category: "Tactical sign")]
	protected Andx_EKAT1Symbol m_eSymbol;

	[Attribute(defvalue: "4", uiwidget: UIWidgets.ComboBox, desc: "Unit size, shown above the frame", enumType: Andx_EKAT1Echelon, category: "Tactical sign")]
	protected Andx_EKAT1Echelon m_eEchelon;

	[Attribute(defvalue: "2", uiwidget: UIWidgets.EditBox, desc: "Left of the frame, for example the company. Up to 2 characters, A-Z and 0-9", category: "Tactical sign")]
	protected string m_sLeft;

	[Attribute(defvalue: "7", uiwidget: UIWidgets.EditBox, desc: "Right of the frame, for example platoon or battalion. Up to 3 characters, A-Z and 0-9", category: "Tactical sign")]
	protected string m_sRight;

	[Attribute(defvalue: "0", uiwidget: UIWidgets.CheckBox, desc: "Black instead of white, for light paint", category: "Tactical sign")]
	protected bool m_bDarkSign;

	[Attribute(defvalue: "15", uiwidget: UIWidgets.ComboBox, desc: "Load class of the truck for bridges, in a ring on the front and on both sides", enums: ParamEnumArray.FromEnum(Andx_EKAT1LoadClass), category: "Load class")]
	protected Andx_EKAT1LoadClass m_eLoadClass;

	[Attribute(defvalue: "Load_Class_15", uiwidget: UIWidgets.EditBox, desc: "Material of the model that shows the load class", category: "Load class")]
	protected string m_sLoadClassSlot;

	protected ref array<string> m_aSlots = {};

	protected static const float MAX_SPEED = 0.5; // m/s

	//------------------------------------------------------------------------------------------------
	static bool IsWreck(notnull IEntity vehicle)
	{
		SCR_DamageManagerComponent damage = SCR_DamageManagerComponent.Cast(vehicle.FindComponent(SCR_DamageManagerComponent));
		return damage && damage.IsDestroyed();
	}

	//------------------------------------------------------------------------------------------------
	static bool IsStanding(notnull IEntity vehicle)
	{
		Physics physics = vehicle.GetPhysics();
		return !physics || physics.GetVelocity().Length() < MAX_SPEED;
	}

	//------------------------------------------------------------------------------------------------
	//! Digits of the plate are black, the sign is white or black
	protected string Remap(string slot, string key)
	{
		if (!m_aSlots.Contains(slot)) // the trailer has fewer signs
			return string.Empty;

		ResourceName material;
		if (m_bDarkSign)
			material = Andx_KAT1SignTable.Get(key + "_Dark");
		if (material.IsEmpty())
			material = Andx_KAT1SignTable.Get(key);
		if (material.IsEmpty())
			material = Andx_KAT1SignTable.Get("Sign_Blank");

		return string.Format("$remap '%1' '%2';", slot, material);
	}

	//------------------------------------------------------------------------------------------------
	protected string Character(string text, int index, string prefix)
	{
		if (index < 0 || index >= text.Length())
			return prefix + "Blank";

		return prefix + text.Substring(index, 1);
	}

	//------------------------------------------------------------------------------------------------
	protected string Clean(string text)
	{
		text.Replace(" ", "");
		text.ToUpper();
		return text;
	}

	//------------------------------------------------------------------------------------------------
	bool IsPlateTaped()
	{
		return m_bPlateTaped;
	}

	//------------------------------------------------------------------------------------------------
	//! Server: cover both plates with tape, or remove it, for everybody
	void SetPlateTaped(bool taped)
	{
		if (taped == m_bPlateTaped)
			return;

		m_bPlateTaped = taped;
		Replication.BumpMe();
		OnTapedChanged();
	}

	//------------------------------------------------------------------------------------------------
	protected void OnTapedChanged()
	{
		Apply(GetOwner());
	}

	//------------------------------------------------------------------------------------------------
	//! For players who join later
	override bool RplSave(ScriptBitWriter writer)
	{
		writer.WriteBool(m_bPlateTaped);
		return true;
	}

	//------------------------------------------------------------------------------------------------
	override bool RplLoad(ScriptBitReader reader)
	{
		bool taped;
		if (!reader.ReadBool(taped))
			return false;

		if (taped != m_bPlateTaped)
		{
			m_bPlateTaped = taped;
			OnTapedChanged();
		}

		return true;
	}

	//------------------------------------------------------------------------------------------------
	void Apply(IEntity owner)
	{
		VObject mesh = owner.GetVObject();
		if (!mesh)
			return;

		string materials[256];
		m_aSlots.Clear();
		for (int i = 0, count = mesh.GetMaterials(materials); i < count; i++)
		{
			m_aSlots.Insert(materials[i]);
		}

		string plate;
		if (!m_bPlateTaped)
			plate = Clean(m_sPlateNumber);

		string left = Clean(m_sLeft);
		string right = Clean(m_sRight);

		string remap = Remap("Sign_Symbol", "Symbol_" + typename.EnumToString(Andx_EKAT1Symbol, m_eSymbol));
		remap += Remap("Sign_Echelon", "Echelon_" + typename.EnumToString(Andx_EKAT1Echelon, m_eEchelon));

		// right-aligned, so that a single character stands next to the frame
		remap += Remap("Sign_Left1", Character(left, left.Length() - 2, "Sign_"));
		remap += Remap("Sign_Left2", Character(left, left.Length() - 1, "Sign_"));

		for (int i = 0; i < 3; i++)
		{
			remap += Remap("Sign_Right" + (i + 1).ToString(), Character(right, i, "Sign_"));
		}

		for (int i = 0; i < 6; i++)
		{
			remap += Remap("Plate_Digit" + (i + 1).ToString(), Character(plate, i, "Plate_"));
		}

		string loadClass = "Sign_Blank";
		if (m_eLoadClass != Andx_EKAT1LoadClass.None)
			loadClass = string.Format("Class_%1", m_eLoadClass);

		remap += Remap(m_sLoadClassSlot, loadClass);

		if (m_bPlateTaped && !m_sTape.IsEmpty())
			remap += string.Format("$remap 'Number_Plate' '%1';", m_sTape);

		owner.SetObject(mesh, remap);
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
		Apply(owner);
	}

#ifdef WORKBENCH
	//------------------------------------------------------------------------------------------------
	override void _WB_OnInit(IEntity owner, inout vector mat[4], IEntitySource src)
	{
		Apply(owner);
	}

	//------------------------------------------------------------------------------------------------
	//! Shows a changed value at once in the World Editor
	override bool _WB_OnKeyChanged(IEntity owner, BaseContainer src, string key, BaseContainerList ownerContainers, IEntity parent)
	{
		Apply(owner);
		return false;
	}
#endif
}

//! At both number plates, from outside: cover both with tape, or remove it from both.
class Andx_KAT1PlateTapeAction : ScriptedUserAction
{
	[Attribute(defvalue: "1", desc: "True covers, false removes")]
	protected bool m_bTape;

	protected Andx_KAT1MarkingsComponent m_Markings;

	//------------------------------------------------------------------------------------------------
	override void Init(IEntity pOwnerEntity, GenericComponent pManagerComponent)
	{
		m_Markings = Andx_KAT1MarkingsComponent.Cast(pOwnerEntity.FindComponent(Andx_KAT1MarkingsComponent));
	}

	//------------------------------------------------------------------------------------------------
	override bool CanBeShownScript(IEntity user)
	{
		ChimeraCharacter character = ChimeraCharacter.Cast(user);
		if (!m_Markings || !character || character.IsInVehicle() || Andx_KAT1MarkingsComponent.IsWreck(GetOwner()))
			return false;

		return m_Markings.IsPlateTaped() != m_bTape;
	}

	//------------------------------------------------------------------------------------------------
	override bool CanBePerformedScript(IEntity user)
	{
		if (Andx_KAT1MarkingsComponent.IsStanding(GetOwner()))
			return true;

		SetCannotPerformReason("The vehicle must stand still");
		return false;
	}

	//------------------------------------------------------------------------------------------------
	//! Checks again: two players may have started at the same time
	override void PerformAction(IEntity pOwnerEntity, IEntity pUserEntity)
	{
		if (Replication.IsServer() && CanBeShownScript(pUserEntity) && CanBePerformedScript(pUserEntity))
			m_Markings.SetPlateTaped(m_bTape);
	}

	//------------------------------------------------------------------------------------------------
	override bool GetActionNameScript(out string outName)
	{
		if (m_bTape)
			outName = "Tape over number plate";
		else
			outName = "Remove tape";

		return true;
	}
}
