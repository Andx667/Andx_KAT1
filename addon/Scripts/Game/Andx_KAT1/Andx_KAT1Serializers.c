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

//! Saved games: convoy flag
class Andx_KAT1FlagComponentSerializer : ScriptedComponentSerializer
{
	//------------------------------------------------------------------------------------------------
	override static typename GetTargetType()
	{
		return Andx_KAT1FlagComponent;
	}

	//------------------------------------------------------------------------------------------------
	override protected ESerializeResult Serialize(notnull IEntity owner, notnull GenericComponent component, notnull SaveContext context)
	{
		int flag = Andx_KAT1FlagComponent.Cast(component).GetFlag();
		context.WriteValue("version", 1);
		context.WriteValue("flag", flag);
		return ESerializeResult.OK;
	}

	//------------------------------------------------------------------------------------------------
	override protected bool Deserialize(notnull IEntity owner, notnull GenericComponent component, notnull LoadContext context)
	{
		int version;
		context.ReadValue("version", version);
		int flag;
		if (context.ReadValue("flag", flag))
			Andx_KAT1FlagComponent.Cast(component).SetFlag(flag);

		return true;
	}
}

//! Saved games: colour of the canvas, rear flap
class Andx_KAT1CanvasComponentSerializer : ScriptedComponentSerializer
{
	//------------------------------------------------------------------------------------------------
	override static typename GetTargetType()
	{
		return Andx_KAT1CanvasComponent;
	}

	//------------------------------------------------------------------------------------------------
	override protected ESerializeResult Serialize(notnull IEntity owner, notnull GenericComponent component, notnull SaveContext context)
	{
		Andx_KAT1CanvasComponent canvas = Andx_KAT1CanvasComponent.Cast(component);
		bool camouflage = canvas.IsCamouflaged();
		bool closed = canvas.IsFlapClosed();
		context.WriteValue("version", 1);
		context.WriteValue("camouflage", camouflage);
		context.WriteValue("flapClosed", closed);
		return ESerializeResult.OK;
	}

	//------------------------------------------------------------------------------------------------
	override protected bool Deserialize(notnull IEntity owner, notnull GenericComponent component, notnull LoadContext context)
	{
		int version;
		context.ReadValue("version", version);
		bool camouflage, closed;
		if (context.ReadValue("camouflage", camouflage) && context.ReadValue("flapClosed", closed))
			Andx_KAT1CanvasComponent.Cast(component).Set(camouflage, closed);

		return true;
	}
}
