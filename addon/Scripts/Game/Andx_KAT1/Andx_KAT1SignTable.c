// Written by tools/build_addon.py
//! Material of every character and symbol on the plates and signs
class Andx_KAT1SignTable
{
	protected static ref map<string, ResourceName> s_mMaterials;

	//------------------------------------------------------------------------------------------------
	static ResourceName Get(string key)
	{
		if (!s_mMaterials)
			Fill();

		ResourceName material;
		s_mMaterials.Find(key, material);
		return material;
	}

	//------------------------------------------------------------------------------------------------
	protected static void Fill()
	{
		s_mMaterials = new map<string, ResourceName>();
		s_mMaterials.Insert("Class_15", "{F3F76AFFF48F0EB8}Assets/Vehicles/Wheeled/KAT1/Data/Signs/Class_15.emat");
		s_mMaterials.Insert("Class_15_Dark", "{2798FCCC367EB558}Assets/Vehicles/Wheeled/KAT1/Data/Signs/Class_15_Dark.emat");
		s_mMaterials.Insert("Class_20", "{77955C79C8C930B7}Assets/Vehicles/Wheeled/KAT1/Data/Signs/Class_20.emat");
		s_mMaterials.Insert("Class_20_Dark", "{8057CF88C044B136}Assets/Vehicles/Wheeled/KAT1/Data/Signs/Class_20_Dark.emat");
		s_mMaterials.Insert("Class_25", "{52FD8C914FB1810B}Assets/Vehicles/Wheeled/KAT1/Data/Signs/Class_25.emat");
		s_mMaterials.Insert("Class_25_Dark", "{6E002ACCAB35FB03}Assets/Vehicles/Wheeled/KAT1/Data/Signs/Class_25_Dark.emat");
		s_mMaterials.Insert("Echelon_Battalion", "{2167E77C8977CC99}Assets/Vehicles/Wheeled/KAT1/Data/Signs/Echelon_Battalion.emat");
		s_mMaterials.Insert("Echelon_Battalion_Dark", "{DBDB3DAB53F97F6C}Assets/Vehicles/Wheeled/KAT1/Data/Signs/Echelon_Battalion_Dark.emat");
		s_mMaterials.Insert("Echelon_Company", "{8F574FF908482648}Assets/Vehicles/Wheeled/KAT1/Data/Signs/Echelon_Company.emat");
		s_mMaterials.Insert("Echelon_Company_Dark", "{7CC3DE5FFF1F01A5}Assets/Vehicles/Wheeled/KAT1/Data/Signs/Echelon_Company_Dark.emat");
		s_mMaterials.Insert("Echelon_None", "{6041D816BDD27B0C}Assets/Vehicles/Wheeled/KAT1/Data/Signs/Echelon_None.emat");
		s_mMaterials.Insert("Echelon_Platoon", "{470DA26798D2EBED}Assets/Vehicles/Wheeled/KAT1/Data/Signs/Echelon_Platoon.emat");
		s_mMaterials.Insert("Echelon_Platoon_Dark", "{C5308FA7656FC811}Assets/Vehicles/Wheeled/KAT1/Data/Signs/Echelon_Platoon_Dark.emat");
		s_mMaterials.Insert("Echelon_Regiment", "{0E8C6FC7B7094D11}Assets/Vehicles/Wheeled/KAT1/Data/Signs/Echelon_Regiment.emat");
		s_mMaterials.Insert("Echelon_Regiment_Dark", "{5ABA890A9559A539}Assets/Vehicles/Wheeled/KAT1/Data/Signs/Echelon_Regiment_Dark.emat");
		s_mMaterials.Insert("Echelon_Section", "{F76433A27A997DCC}Assets/Vehicles/Wheeled/KAT1/Data/Signs/Echelon_Section.emat");
		s_mMaterials.Insert("Echelon_Section_Dark", "{79AF7E85E24A32DE}Assets/Vehicles/Wheeled/KAT1/Data/Signs/Echelon_Section_Dark.emat");
		s_mMaterials.Insert("Echelon_Squad", "{C52DD80E9BBBC0EB}Assets/Vehicles/Wheeled/KAT1/Data/Signs/Echelon_Squad.emat");
		s_mMaterials.Insert("Echelon_Squad_Dark", "{CD279FA777310FAC}Assets/Vehicles/Wheeled/KAT1/Data/Signs/Echelon_Squad_Dark.emat");
		s_mMaterials.Insert("Sign_0", "{6FC31318B4FBB4AC}Assets/Vehicles/Wheeled/KAT1/Data/Signs/Sign_0.emat");
		s_mMaterials.Insert("Sign_0_Dark", "{7E11B8E51C6ECBFA}Assets/Vehicles/Wheeled/KAT1/Data/Signs/Sign_0_Dark.emat");
		s_mMaterials.Insert("Sign_1", "{B0A0AD2F5FB19A6B}Assets/Vehicles/Wheeled/KAT1/Data/Signs/Sign_1.emat");
		s_mMaterials.Insert("Sign_1_Dark", "{50F21B81A5FE30D5}Assets/Vehicles/Wheeled/KAT1/Data/Signs/Sign_1_Dark.emat");
		s_mMaterials.Insert("Sign_2", "{36C3B5EA6242FBF3}Assets/Vehicles/Wheeled/KAT1/Data/Signs/Sign_2.emat");
		s_mMaterials.Insert("Sign_2_Dark", "{E3C329AB1298959F}Assets/Vehicles/Wheeled/KAT1/Data/Signs/Sign_2_Dark.emat");
		s_mMaterials.Insert("Sign_3", "{7B65109FC4809FE8}Assets/Vehicles/Wheeled/KAT1/Data/Signs/Sign_3.emat");
		s_mMaterials.Insert("Sign_3_Dark", "{2D27232FF89FF8F9}Assets/Vehicles/Wheeled/KAT1/Data/Signs/Sign_3_Dark.emat");
		s_mMaterials.Insert("Sign_4", "{6AA58D55941B9704}Assets/Vehicles/Wheeled/KAT1/Data/Signs/Sign_4.emat");
		s_mMaterials.Insert("Sign_4_Dark", "{D3B06DD22DAA9359}Assets/Vehicles/Wheeled/KAT1/Data/Signs/Sign_4_Dark.emat");
		s_mMaterials.Insert("Sign_5", "{A529BF4FF11A06E6}Assets/Vehicles/Wheeled/KAT1/Data/Signs/Sign_5.emat");
		s_mMaterials.Insert("Sign_5_Dark", "{6A1BF76C908442A4}Assets/Vehicles/Wheeled/KAT1/Data/Signs/Sign_5_Dark.emat");
		s_mMaterials.Insert("Sign_6", "{D3A642AF0B52A008}Assets/Vehicles/Wheeled/KAT1/Data/Signs/Sign_6.emat");
		s_mMaterials.Insert("Sign_6_Dark", "{3E59002013D4F7F7}Assets/Vehicles/Wheeled/KAT1/Data/Signs/Sign_6_Dark.emat");
		s_mMaterials.Insert("Sign_7", "{B3ABD19D9D3020B5}Assets/Vehicles/Wheeled/KAT1/Data/Signs/Sign_7.emat");
		s_mMaterials.Insert("Sign_7_Dark", "{6F6E5F86763CAC07}Assets/Vehicles/Wheeled/KAT1/Data/Signs/Sign_7_Dark.emat");
		s_mMaterials.Insert("Sign_8", "{94AF57E410F7081C}Assets/Vehicles/Wheeled/KAT1/Data/Signs/Sign_8.emat");
		s_mMaterials.Insert("Sign_8_Dark", "{09B83B73DBF44BB6}Assets/Vehicles/Wheeled/KAT1/Data/Signs/Sign_8_Dark.emat");
		s_mMaterials.Insert("Sign_9", "{9B0A0FBC4D147FA7}Assets/Vehicles/Wheeled/KAT1/Data/Signs/Sign_9.emat");
		s_mMaterials.Insert("Sign_9_Dark", "{932577AFE7ABC12F}Assets/Vehicles/Wheeled/KAT1/Data/Signs/Sign_9_Dark.emat");
		s_mMaterials.Insert("Sign_A", "{9DB7B543EAFA77B4}Assets/Vehicles/Wheeled/KAT1/Data/Signs/Sign_A.emat");
		s_mMaterials.Insert("Sign_A_Dark", "{8613B5B3DC0B71DC}Assets/Vehicles/Wheeled/KAT1/Data/Signs/Sign_A_Dark.emat");
		s_mMaterials.Insert("Sign_B", "{5D7587A67213F24A}Assets/Vehicles/Wheeled/KAT1/Data/Signs/Sign_B.emat");
		s_mMaterials.Insert("Sign_B_Dark", "{0528235DFAE867C9}Assets/Vehicles/Wheeled/KAT1/Data/Signs/Sign_B_Dark.emat");
		s_mMaterials.Insert("Sign_Blank", "{C586EE532A05E550}Assets/Vehicles/Wheeled/KAT1/Data/Signs/Sign_Blank.emat");
		s_mMaterials.Insert("Sign_C", "{073194EDF68F1C3A}Assets/Vehicles/Wheeled/KAT1/Data/Signs/Sign_C.emat");
		s_mMaterials.Insert("Sign_C_Dark", "{D7175CCF84849A20}Assets/Vehicles/Wheeled/KAT1/Data/Signs/Sign_C_Dark.emat");
		s_mMaterials.Insert("Sign_D", "{FA405A624F962EEE}Assets/Vehicles/Wheeled/KAT1/Data/Signs/Sign_D.emat");
		s_mMaterials.Insert("Sign_D_Dark", "{CDD43BEAAA333EEF}Assets/Vehicles/Wheeled/KAT1/Data/Signs/Sign_D_Dark.emat");
		s_mMaterials.Insert("Sign_E", "{8BD8D620C21A4404}Assets/Vehicles/Wheeled/KAT1/Data/Signs/Sign_E.emat");
		s_mMaterials.Insert("Sign_E_Dark", "{83E3DA4515002439}Assets/Vehicles/Wheeled/KAT1/Data/Signs/Sign_E_Dark.emat");
		s_mMaterials.Insert("Sign_F", "{9C0B58A3D9D22389}Assets/Vehicles/Wheeled/KAT1/Data/Signs/Sign_F.emat");
		s_mMaterials.Insert("Sign_F_Dark", "{E1B0BE3CECF45D6F}Assets/Vehicles/Wheeled/KAT1/Data/Signs/Sign_F_Dark.emat");
		s_mMaterials.Insert("Sign_G", "{DCA26D5B2232F1B4}Assets/Vehicles/Wheeled/KAT1/Data/Signs/Sign_G.emat");
		s_mMaterials.Insert("Sign_G_Dark", "{489F25D13D9AF037}Assets/Vehicles/Wheeled/KAT1/Data/Signs/Sign_G_Dark.emat");
		s_mMaterials.Insert("Sign_H", "{7ACC4111BEF1B9A4}Assets/Vehicles/Wheeled/KAT1/Data/Signs/Sign_H.emat");
		s_mMaterials.Insert("Sign_H_Dark", "{B5F01896778C6CBA}Assets/Vehicles/Wheeled/KAT1/Data/Signs/Sign_H_Dark.emat");
		s_mMaterials.Insert("Sign_I", "{B0DAAD4BAD614339}Assets/Vehicles/Wheeled/KAT1/Data/Signs/Sign_I.emat");
		s_mMaterials.Insert("Sign_I_Dark", "{14E555D5826850E2}Assets/Vehicles/Wheeled/KAT1/Data/Signs/Sign_I_Dark.emat");
		s_mMaterials.Insert("Sign_J", "{004C216CDE221995}Assets/Vehicles/Wheeled/KAT1/Data/Signs/Sign_J.emat");
		s_mMaterials.Insert("Sign_J_Dark", "{2154C190D33C5D8B}Assets/Vehicles/Wheeled/KAT1/Data/Signs/Sign_J_Dark.emat");
		s_mMaterials.Insert("Sign_K", "{F2301978FBDC4E08}Assets/Vehicles/Wheeled/KAT1/Data/Signs/Sign_K.emat");
		s_mMaterials.Insert("Sign_K_Dark", "{8C46A4D1451E6646}Assets/Vehicles/Wheeled/KAT1/Data/Signs/Sign_K_Dark.emat");
		s_mMaterials.Insert("Sign_L", "{95AB02E1AF70C478}Assets/Vehicles/Wheeled/KAT1/Data/Signs/Sign_L.emat");
		s_mMaterials.Insert("Sign_L_Dark", "{898DF9A6662E60BB}Assets/Vehicles/Wheeled/KAT1/Data/Signs/Sign_L_Dark.emat");
		s_mMaterials.Insert("Sign_M", "{24D838DA366C0979}Assets/Vehicles/Wheeled/KAT1/Data/Signs/Sign_M.emat");
		s_mMaterials.Insert("Sign_M_Dark", "{0EF0065818242828}Assets/Vehicles/Wheeled/KAT1/Data/Signs/Sign_M_Dark.emat");
		s_mMaterials.Insert("Sign_N", "{BBD555D204D73ACD}Assets/Vehicles/Wheeled/KAT1/Data/Signs/Sign_N.emat");
		s_mMaterials.Insert("Sign_N_Dark", "{6A1308EE1C0A4477}Assets/Vehicles/Wheeled/KAT1/Data/Signs/Sign_N_Dark.emat");
		s_mMaterials.Insert("Sign_O", "{9595F7F0A5A20613}Assets/Vehicles/Wheeled/KAT1/Data/Signs/Sign_O.emat");
		s_mMaterials.Insert("Sign_O_Dark", "{A4AEF09AE83D2451}Assets/Vehicles/Wheeled/KAT1/Data/Signs/Sign_O_Dark.emat");
		s_mMaterials.Insert("Sign_P", "{5EABCC4E8FFBCE53}Assets/Vehicles/Wheeled/KAT1/Data/Signs/Sign_P.emat");
		s_mMaterials.Insert("Sign_P_Dark", "{7531867B294ACBCE}Assets/Vehicles/Wheeled/KAT1/Data/Signs/Sign_P_Dark.emat");
		s_mMaterials.Insert("Sign_Q", "{5C00C35303D2EF77}Assets/Vehicles/Wheeled/KAT1/Data/Signs/Sign_Q.emat");
		s_mMaterials.Insert("Sign_Q_Dark", "{A6435DCFBF49F07C}Assets/Vehicles/Wheeled/KAT1/Data/Signs/Sign_Q_Dark.emat");
		s_mMaterials.Insert("Sign_R", "{6A330A21CFD85580}Assets/Vehicles/Wheeled/KAT1/Data/Signs/Sign_R.emat");
		s_mMaterials.Insert("Sign_R_Dark", "{F2777400806FCE85}Assets/Vehicles/Wheeled/KAT1/Data/Signs/Sign_R_Dark.emat");
		s_mMaterials.Insert("Sign_S", "{D709893841E9A500}Assets/Vehicles/Wheeled/KAT1/Data/Signs/Sign_S.emat");
		s_mMaterials.Insert("Sign_S_Dark", "{30C3820EDC6F3274}Assets/Vehicles/Wheeled/KAT1/Data/Signs/Sign_S_Dark.emat");
		s_mMaterials.Insert("Sign_T", "{8A73E79F844AFE8E}Assets/Vehicles/Wheeled/KAT1/Data/Signs/Sign_T.emat");
		s_mMaterials.Insert("Sign_T_Dark", "{CC179DE0E459ACCD}Assets/Vehicles/Wheeled/KAT1/Data/Signs/Sign_T_Dark.emat");
		s_mMaterials.Insert("Sign_U", "{D9FED9AEEC10D675}Assets/Vehicles/Wheeled/KAT1/Data/Signs/Sign_U.emat");
		s_mMaterials.Insert("Sign_U_Dark", "{4A94549DD2572486}Assets/Vehicles/Wheeled/KAT1/Data/Signs/Sign_U_Dark.emat");
		s_mMaterials.Insert("Sign_V", "{A039CBBB60ED7ACE}Assets/Vehicles/Wheeled/KAT1/Data/Signs/Sign_V.emat");
		s_mMaterials.Insert("Sign_V_Dark", "{64348FE634C23783}Assets/Vehicles/Wheeled/KAT1/Data/Signs/Sign_V_Dark.emat");
		s_mMaterials.Insert("Sign_W", "{1F79B8C0E83E374C}Assets/Vehicles/Wheeled/KAT1/Data/Signs/Sign_W.emat");
		s_mMaterials.Insert("Sign_W_Dark", "{D9D808D0E4E71901}Assets/Vehicles/Wheeled/KAT1/Data/Signs/Sign_W_Dark.emat");
		s_mMaterials.Insert("Sign_X", "{523670B6D68A8F0D}Assets/Vehicles/Wheeled/KAT1/Data/Signs/Sign_X.emat");
		s_mMaterials.Insert("Sign_X_Dark", "{7F16F8E205E0A616}Assets/Vehicles/Wheeled/KAT1/Data/Signs/Sign_X_Dark.emat");
		s_mMaterials.Insert("Sign_Y", "{91052F2C3A2AD65C}Assets/Vehicles/Wheeled/KAT1/Data/Signs/Sign_Y.emat");
		s_mMaterials.Insert("Sign_Y_Dark", "{9697461519F7621A}Assets/Vehicles/Wheeled/KAT1/Data/Signs/Sign_Y_Dark.emat");
		s_mMaterials.Insert("Sign_Z", "{4C82D1F48C03FD36}Assets/Vehicles/Wheeled/KAT1/Data/Signs/Sign_Z.emat");
		s_mMaterials.Insert("Sign_Z_Dark", "{45155F159DF52DC9}Assets/Vehicles/Wheeled/KAT1/Data/Signs/Sign_Z_Dark.emat");
		s_mMaterials.Insert("Symbol_AirDefence", "{EB5FF949589C3912}Assets/Vehicles/Wheeled/KAT1/Data/Signs/Symbol_AirDefence.emat");
		s_mMaterials.Insert("Symbol_AirDefence_Dark", "{55D6EF08F7A1B992}Assets/Vehicles/Wheeled/KAT1/Data/Signs/Symbol_AirDefence_Dark.emat");
		s_mMaterials.Insert("Symbol_Armour", "{9994CA095A963EE1}Assets/Vehicles/Wheeled/KAT1/Data/Signs/Symbol_Armour.emat");
		s_mMaterials.Insert("Symbol_Armour_Dark", "{9EC7528A4D93092C}Assets/Vehicles/Wheeled/KAT1/Data/Signs/Symbol_Armour_Dark.emat");
		s_mMaterials.Insert("Symbol_Artillery", "{872CA744656C2DCD}Assets/Vehicles/Wheeled/KAT1/Data/Signs/Symbol_Artillery.emat");
		s_mMaterials.Insert("Symbol_Artillery_Dark", "{FA20303322A02476}Assets/Vehicles/Wheeled/KAT1/Data/Signs/Symbol_Artillery_Dark.emat");
		s_mMaterials.Insert("Symbol_Engineers", "{5A0C7E1628057A39}Assets/Vehicles/Wheeled/KAT1/Data/Signs/Symbol_Engineers.emat");
		s_mMaterials.Insert("Symbol_Engineers_Dark", "{37FD7D9266563748}Assets/Vehicles/Wheeled/KAT1/Data/Signs/Symbol_Engineers_Dark.emat");
		s_mMaterials.Insert("Symbol_FDGOUltras", "{ED8032ADA30E11E7}Assets/Vehicles/Wheeled/KAT1/Data/Signs/Symbol_FDGOUltras.emat");
		s_mMaterials.Insert("Symbol_FDGOUltras_Dark", "{87F6212B9E70EC8C}Assets/Vehicles/Wheeled/KAT1/Data/Signs/Symbol_FDGOUltras_Dark.emat");
		s_mMaterials.Insert("Symbol_Frame", "{51D26B394E2E8BEF}Assets/Vehicles/Wheeled/KAT1/Data/Signs/Symbol_Frame.emat");
		s_mMaterials.Insert("Symbol_Frame_Dark", "{81ABD88D4DD075E9}Assets/Vehicles/Wheeled/KAT1/Data/Signs/Symbol_Frame_Dark.emat");
		s_mMaterials.Insert("Symbol_Headquarters", "{1CD8551C1A552223}Assets/Vehicles/Wheeled/KAT1/Data/Signs/Symbol_Headquarters.emat");
		s_mMaterials.Insert("Symbol_Headquarters_Dark", "{FE745CF4A6156F91}Assets/Vehicles/Wheeled/KAT1/Data/Signs/Symbol_Headquarters_Dark.emat");
		s_mMaterials.Insert("Symbol_Infantry", "{B8AA04147D3F4C9A}Assets/Vehicles/Wheeled/KAT1/Data/Signs/Symbol_Infantry.emat");
		s_mMaterials.Insert("Symbol_Infantry_Dark", "{0B076108399DCCAD}Assets/Vehicles/Wheeled/KAT1/Data/Signs/Symbol_Infantry_Dark.emat");
		s_mMaterials.Insert("Symbol_Maintenance", "{A80BA8F6DF53EF7A}Assets/Vehicles/Wheeled/KAT1/Data/Signs/Symbol_Maintenance.emat");
		s_mMaterials.Insert("Symbol_Maintenance_Dark", "{D85A3166A3B3040B}Assets/Vehicles/Wheeled/KAT1/Data/Signs/Symbol_Maintenance_Dark.emat");
		s_mMaterials.Insert("Symbol_MechInfantry", "{0D0451A666B40235}Assets/Vehicles/Wheeled/KAT1/Data/Signs/Symbol_MechInfantry.emat");
		s_mMaterials.Insert("Symbol_MechInfantry_Dark", "{8F8E2DFC171E348B}Assets/Vehicles/Wheeled/KAT1/Data/Signs/Symbol_MechInfantry_Dark.emat");
		s_mMaterials.Insert("Symbol_Medical", "{1BFA77CA76B0843F}Assets/Vehicles/Wheeled/KAT1/Data/Signs/Symbol_Medical.emat");
		s_mMaterials.Insert("Symbol_Medical_Dark", "{CCC35E1F53441D79}Assets/Vehicles/Wheeled/KAT1/Data/Signs/Symbol_Medical_Dark.emat");
		s_mMaterials.Insert("Symbol_None", "{BBB945750F78D8E2}Assets/Vehicles/Wheeled/KAT1/Data/Signs/Symbol_None.emat");
		s_mMaterials.Insert("Symbol_Recon", "{7F791A30AF0D53E7}Assets/Vehicles/Wheeled/KAT1/Data/Signs/Symbol_Recon.emat");
		s_mMaterials.Insert("Symbol_Recon_Dark", "{B844BECB0D3678A8}Assets/Vehicles/Wheeled/KAT1/Data/Signs/Symbol_Recon_Dark.emat");
		s_mMaterials.Insert("Symbol_Signals", "{508D2C8207A3621D}Assets/Vehicles/Wheeled/KAT1/Data/Signs/Symbol_Signals.emat");
		s_mMaterials.Insert("Symbol_Signals_Dark", "{00A92B49F2C2F056}Assets/Vehicles/Wheeled/KAT1/Data/Signs/Symbol_Signals_Dark.emat");
		s_mMaterials.Insert("Symbol_Supply", "{82F615275937D2D8}Assets/Vehicles/Wheeled/KAT1/Data/Signs/Symbol_Supply.emat");
		s_mMaterials.Insert("Symbol_Supply_Dark", "{D5CCCB717719D253}Assets/Vehicles/Wheeled/KAT1/Data/Signs/Symbol_Supply_Dark.emat");
		s_mMaterials.Insert("Symbol_Transport", "{BA2E6D76B0E7B5DD}Assets/Vehicles/Wheeled/KAT1/Data/Signs/Symbol_Transport.emat");
		s_mMaterials.Insert("Symbol_Transport_Dark", "{B64C8DCE8BE535E3}Assets/Vehicles/Wheeled/KAT1/Data/Signs/Symbol_Transport_Dark.emat");
		s_mMaterials.Insert("Text_Tank1", "{5AA13E426C59D2FD}Assets/Vehicles/Wheeled/KAT1/Data/Signs/Text_Tank1.emat");
		s_mMaterials.Insert("Text_Tank1_Dark", "{0D1C4EE1AF1EC002}Assets/Vehicles/Wheeled/KAT1/Data/Signs/Text_Tank1_Dark.emat");
		s_mMaterials.Insert("Text_Tank2", "{3F3409B8383D17D2}Assets/Vehicles/Wheeled/KAT1/Data/Signs/Text_Tank2.emat");
		s_mMaterials.Insert("Text_Tank2_Dark", "{5F10C4EE344EDDB1}Assets/Vehicles/Wheeled/KAT1/Data/Signs/Text_Tank2_Dark.emat");
		s_mMaterials.Insert("Text_Tank3", "{78A4C4380534E2FE}Assets/Vehicles/Wheeled/KAT1/Data/Signs/Text_Tank3.emat");
		s_mMaterials.Insert("Text_Tank3_Dark", "{2AAFD7A17711D436}Assets/Vehicles/Wheeled/KAT1/Data/Signs/Text_Tank3_Dark.emat");
		s_mMaterials.Insert("Plate_0", "{7E11B8E51C6ECBFA}Assets/Vehicles/Wheeled/KAT1/Data/Signs/Sign_0_Dark.emat");
		s_mMaterials.Insert("Plate_1", "{50F21B81A5FE30D5}Assets/Vehicles/Wheeled/KAT1/Data/Signs/Sign_1_Dark.emat");
		s_mMaterials.Insert("Plate_2", "{E3C329AB1298959F}Assets/Vehicles/Wheeled/KAT1/Data/Signs/Sign_2_Dark.emat");
		s_mMaterials.Insert("Plate_3", "{2D27232FF89FF8F9}Assets/Vehicles/Wheeled/KAT1/Data/Signs/Sign_3_Dark.emat");
		s_mMaterials.Insert("Plate_4", "{D3B06DD22DAA9359}Assets/Vehicles/Wheeled/KAT1/Data/Signs/Sign_4_Dark.emat");
		s_mMaterials.Insert("Plate_5", "{6A1BF76C908442A4}Assets/Vehicles/Wheeled/KAT1/Data/Signs/Sign_5_Dark.emat");
		s_mMaterials.Insert("Plate_6", "{3E59002013D4F7F7}Assets/Vehicles/Wheeled/KAT1/Data/Signs/Sign_6_Dark.emat");
		s_mMaterials.Insert("Plate_7", "{6F6E5F86763CAC07}Assets/Vehicles/Wheeled/KAT1/Data/Signs/Sign_7_Dark.emat");
		s_mMaterials.Insert("Plate_8", "{09B83B73DBF44BB6}Assets/Vehicles/Wheeled/KAT1/Data/Signs/Sign_8_Dark.emat");
		s_mMaterials.Insert("Plate_9", "{932577AFE7ABC12F}Assets/Vehicles/Wheeled/KAT1/Data/Signs/Sign_9_Dark.emat");
		s_mMaterials.Insert("Plate_Blank", "{C586EE532A05E550}Assets/Vehicles/Wheeled/KAT1/Data/Signs/Sign_Blank.emat");
	}
}
