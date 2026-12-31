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

enum Andx_EKAT1LoadClass
{
	None = 0,
	Class15 = 15,
	Class20 = 20,
	Class25 = 25
}

[ComponentEditorProps(category: "Andx/KAT1", description: "Number plate, load class and tactical sign, editable per vehicle in the World Editor")]
class Andx_KAT1MarkingsComponentClass : Andx_CoreMarkingsComponentClass
{
}

//! Number plate and tactical sign from Andx Core, with the symbols and the load class of the KAT1
class Andx_KAT1MarkingsComponent : Andx_CoreMarkingsComponent
{
	[Attribute(defvalue: "2", uiwidget: UIWidgets.ComboBox, desc: "Symbol in the frame", enumType: Andx_EKAT1Symbol, category: "Tactical sign")]
	protected Andx_EKAT1Symbol m_eSymbol;

	[Attribute(defvalue: "15", uiwidget: UIWidgets.ComboBox, desc: "Load class of the truck for bridges, in a ring on the front and on both sides", enums: ParamEnumArray.FromEnum(Andx_EKAT1LoadClass), category: "Load class")]
	protected Andx_EKAT1LoadClass m_eLoadClass;

	[Attribute(defvalue: "Load_Class_15", uiwidget: UIWidgets.EditBox, desc: "Material of the model that shows the load class", category: "Load class")]
	protected string m_sLoadClassSlot;

	//------------------------------------------------------------------------------------------------
	override protected string GetSymbol()
	{
		return typename.EnumToString(Andx_EKAT1Symbol, m_eSymbol);
	}

	//------------------------------------------------------------------------------------------------
	override protected ResourceName GetMaterial(string key)
	{
		return Andx_KAT1SignTable.Get(key);
	}

	//------------------------------------------------------------------------------------------------
	override protected string GetMore(notnull array<string> slots)
	{
		string loadClass = "Sign_Blank";
		if (m_eLoadClass != Andx_EKAT1LoadClass.None)
			loadClass = string.Format("Class_%1", m_eLoadClass);

		return Remap(slots, m_sLoadClassSlot, loadClass);
	}
}
