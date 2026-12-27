[ComponentEditorProps(category: "Andx/KAT1", description: "Coupling at the rear of a truck, where a trailer can be hitched")]
class Andx_KAT1HitchComponentClass : ScriptComponentClass
{
}

//! Truck side of the coupling: only knows where it is. Everything else is done by the trailer.
class Andx_KAT1HitchComponent : ScriptComponent
{
	[Attribute(defvalue: "0 1.08 -4.3", uiwidget: UIWidgets.Coords, desc: "Middle of the coupling")]
	protected vector m_vPosition;

	protected static ref array<Andx_KAT1HitchComponent> s_aAll = {};

	//------------------------------------------------------------------------------------------------
	vector GetPosition()
	{
		return m_vPosition;
	}

	//------------------------------------------------------------------------------------------------
	vector GetWorldPosition()
	{
		return GetOwner().CoordToParent(m_vPosition);
	}

	//------------------------------------------------------------------------------------------------
	//! \return the closest free coupling within reach, seen from the drawbar and the axle of a trailer
	static Andx_KAT1HitchComponent FindNear(vector eye, vector axle, float reach)
	{
		Andx_KAT1HitchComponent best;
		foreach (Andx_KAT1HitchComponent hitch : s_aAll)
		{
			if (!hitch || !hitch.GetOwner())
				continue;

			vector position = hitch.GetWorldPosition();
			float distance = vector.Distance(eye, position);
			if (distance > reach || Andx_KAT1PartComponent.IsWreck(hitch.GetOwner()) || Andx_KAT1TrailerComponent.FindBehind(hitch.GetOwner()))
				continue;

			// the trailer has to stand behind the truck, not beside or under it
			vector back = -hitch.GetOwner().GetWorldTransformAxis(2);
			if (vector.Dot(back, (axle - position).Normalized()) < 0.35)
				continue;

			reach = distance;
			best = hitch;
		}

		return best;
	}

	//------------------------------------------------------------------------------------------------
	override void OnPostInit(IEntity owner)
	{
		super.OnPostInit(owner);

		if (GetGame().InPlayMode())
			s_aAll.Insert(this);
	}

	//------------------------------------------------------------------------------------------------
	override void OnDelete(IEntity owner)
	{
		s_aAll.RemoveItem(this);
		super.OnDelete(owner);
	}
}
