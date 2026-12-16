/* Genere par tools/collective_steps.py : etapes collectives des quetes (hachages CRC32). */
constexpr CollectiveWrite CollectiveWrites[] = {
    { 0x70593d9a, 1 }, /* Fire_Relic_Bridge_Enemy_A_Die */
    { 0x37f9474a, 1 }, /* Fire_Relic_Bridge_Enemy_B_Die */
    { 0xc74e8206, 1 }, /* Fire_Relic_GoDeathMt */
    { 0xf0481484, 1 }, /* Fire_Relic_NPC020_Follow */
    { 0xf44a4daa, 1 }, /* Fire_Relic_DeathBridgeONOFF */
    { 0x8c2f6b2b, 1 }, /* Fire_Relic_DemoArea_Demo346_4 */
    { 0xda125571, 1 }, /* IsPlayed_Demo346_3 */
    { 0x1144f688, 1 }, /* Fire_Relic_BattlePlaying_AreaInAppear */
    { 0xbb2f686a, 1 }, /* Fire_Relic_Battle */
    { 0xc74b64b5, 1 }, /* Fire_Relic_BattlePlaying_ForceSavePos_YunBo_Cannon1st */
    { 0xa63e71d2, 1 }, /* Fire_Relic_BattlePlaying_HintArea1_OFF */
    { 0x5889819c, 1 }, /* Fire_Relic_DeathMt_Wind_OFF */
    { 0x25700b4d, 1 }, /* Fire_Relic_Demo346_4 */
    { 0xc5e912ef, 1 }, /* Fire_Relic_Demo346_4_1st */
    { 0x4c555813, 1 }, /* Fire_Relic_FireRelicONOFF */
    { 0xcff6edb9, 1 }, /* Fire_Relic_Rready_NPC020_Wink */
    { 0x37084103, 1 }, /* Fire_Relic_WhistleMessage */
    { 0x45a231c1, 1 }, /* Fire_Relic_YunboStopGo */
    { 0x4476c0d2, 1 }, /* IsPlayed_Demo346_4 */
    { 0xaa78a1fe, 1 }, /* IsPlayed_Demo346_6 */
    { 0x1abcb1c6, 0 }, /* Fire_Relic_DeathMT_Cannon1 */
    { 0x27d6a694, 1 }, /* Fire_Relic_BattlePlaying_ForceSavePos_YunBo_Cannon2nd */
    { 0x83b5e07c, 0 }, /* Fire_Relic_DeathMT_Cannon2 */
    { 0xc74b64b5, 0 }, /* Fire_Relic_BattlePlaying_ForceSavePos_YunBo_Cannon1st */
    { 0x5ec7e5ac, 1 }, /* Fire_Relic_BattlePlaying */
    { 0x48e010ae, 1 }, /* Fire_Relic_StopForever_VolcanicPlume */
    { 0x0d8173f7, 1 }, /* IsPlayed_Demo114_0 */
    { 0xf4b2d0ea, 0 }, /* Fire_Relic_DeathMT_Cannon3 */
    { 0xf0481484, 0 }, /* Fire_Relic_NPC020_Follow */
    { 0x45a231c1, 0 }, /* Fire_Relic_YunboStopGo */
    { 0x1144f688, 0 }, /* Fire_Relic_BattlePlaying_AreaInAppear */
    { 0x27d6a694, 0 }, /* Fire_Relic_BattlePlaying_ForceSavePos_YunBo_Cannon2nd */
};
constexpr CollectiveStep CollectiveSteps[] = {
    { 0, "Rudania pont abaisse", 0xc1ce70c1, 0, 8 }, /* Fire_Relic_Bridge */
    { 0, "Rudania canon 1", 0x97ae312d, 8, 13 }, /* Fire_Relic_Battle1stAttack */
    { 0, "Rudania canon 2", 0x2e43b5dc, 21, 3 }, /* Fire_Relic_Battle2ndAttack */
    { 0, "Rudania canon 3", 0x122c85fb, 24, 8 }, /* Fire_Relic_Battle3rdAttack */
};
constexpr CollectiveChain CollectiveChains[] = {
    { "Rudania", 0xf9358e02, "MainFieldDungeon/RemainsFire", 0x84a6b839, "Demo705_0", "EnterRemainFire", 0x3bbf8b05, 0, 4 },
};
