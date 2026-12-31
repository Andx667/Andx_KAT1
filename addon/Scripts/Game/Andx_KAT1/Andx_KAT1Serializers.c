//! Saved games: tape on the number plates
class Andx_KAT1MarkingsComponentSerializer : Andx_CoreMarkingsComponentSerializer
{
	//------------------------------------------------------------------------------------------------
	override static typename GetTargetType()
	{
		return Andx_KAT1MarkingsComponent;
	}
}

//! Saved games: canvas up or down, its colour, rear flap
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
		bool fitted = canvas.IsFitted();
		context.WriteValue("version", 2);
		context.WriteValue("camouflage", camouflage);
		context.WriteValue("flapClosed", closed);
		context.WriteValue("fitted", fitted);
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

		bool fitted;
		if (version > 1 && context.ReadValue("fitted", fitted))
			Andx_KAT1CanvasComponent.Cast(component).SetFitted(fitted);

		return true;
	}
}

//! Saved games: command post set up, door
class Andx_KAT1CommandPostComponentSerializer : ScriptedComponentSerializer
{
	//------------------------------------------------------------------------------------------------
	override static typename GetTargetType()
	{
		return Andx_KAT1CommandPostComponent;
	}

	//------------------------------------------------------------------------------------------------
	override protected ESerializeResult Serialize(notnull IEntity owner, notnull GenericComponent component, notnull SaveContext context)
	{
		Andx_KAT1CommandPostComponent post = Andx_KAT1CommandPostComponent.Cast(component);
		bool setUp = post.IsSetUp();
		bool open = post.IsDoorOpen();
		context.WriteValue("version", 1);
		context.WriteValue("setUp", setUp);
		context.WriteValue("doorOpen", open);
		return ESerializeResult.OK;
	}

	//------------------------------------------------------------------------------------------------
	override protected bool Deserialize(notnull IEntity owner, notnull GenericComponent component, notnull LoadContext context)
	{
		int version;
		context.ReadValue("version", version);
		bool setUp, open;
		if (context.ReadValue("setUp", setUp) && context.ReadValue("doorOpen", open))
			Andx_KAT1CommandPostComponent.Cast(component).Set(setUp, open);

		return true;
	}
}
