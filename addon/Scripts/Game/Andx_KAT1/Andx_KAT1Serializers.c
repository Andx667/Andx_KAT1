//! Saved games: tape on the number plates
class Andx_KAT1MarkingsComponentSerializer : ScriptedComponentSerializer
{
	//------------------------------------------------------------------------------------------------
	override static typename GetTargetType()
	{
		return Andx_KAT1MarkingsComponent;
	}

	//------------------------------------------------------------------------------------------------
	override protected ESerializeResult Serialize(notnull IEntity owner, notnull GenericComponent component, notnull SaveContext context)
	{
		bool taped = Andx_KAT1MarkingsComponent.Cast(component).IsPlateTaped();
		context.WriteValue("version", 1);
		context.WriteValue("plateTaped", taped);
		return ESerializeResult.OK;
	}

	//------------------------------------------------------------------------------------------------
	override protected bool Deserialize(notnull IEntity owner, notnull GenericComponent component, notnull LoadContext context)
	{
		int version;
		context.ReadValue("version", version);
		bool taped;
		if (context.ReadValue("plateTaped", taped))
			Andx_KAT1MarkingsComponent.Cast(component).SetPlateTaped(taped);

		return true;
	}
}
