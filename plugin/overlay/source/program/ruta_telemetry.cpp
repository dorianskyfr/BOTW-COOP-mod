#include "ruta_telemetry.hpp"

#if defined(COOP_TEST_RUTA) && defined(COOP_REMOTE_PAD)

#include "clock.hpp"
#include "cutscene.hpp"
#include "flags.hpp"
#include "game.hpp"
#include <lib/util/sys/modules.hpp>

#include <charconv>
#include <cmath>
#include <cstring>
#include <string_view>

namespace coop::ruta_telemetry {
    namespace {
        struct Camera {
            float m_View[12] = {};
            float m_Fovy = 0.0f;
            float m_Aspect = 0.0f;
        };

        template <typename T>
        bool Read(std::uintptr_t address, T& out) {
            if (!coop::game::CanReadMemory(address, sizeof(out)))
                return false;
            std::memcpy(&out, reinterpret_cast<const void*>(address), sizeof(out));
            return true;
        }

        bool ReadCamera(Camera& out) {
            // Version 1.9.0. Le singleton contient le premier viewport à +0x28.
            // Les accesseurs de 0x10ed800 et 0xeb2a34 donnent le sélecteur et la matrice de vue.
            const auto base = exl::util::GetMainModuleInfo().m_Total.m_Start;
            std::uintptr_t manager = 0, projectionVtable = 0, view = 0;
            unsigned index = 0;
            if (!Read(base + 0x1e39d10, manager) || manager == 0
                    || !Read(manager + 0x38, projectionVtable) || projectionVtable != base + 0x1d05380
                    || !Read(manager + 0x104, index) || index >= 2
                    || !Read(manager + 0x108 + index * sizeof(view), view) || view == 0
                    || !Read(view + 8, out.m_View) || !Read(view + 0x74, out.m_Fovy)
                    || !Read(manager + 0xe8, out.m_Aspect))
                return false;
            if (!(out.m_Fovy > 0.15f && out.m_Fovy < 2.7f && out.m_Aspect > 0.5f && out.m_Aspect < 4.0f))
                return false;
            for (float value : out.m_View)
                if (!std::isfinite(value))
                    return false;
            for (int row = 0; row < 12; row += 4) {
                const float norm = out.m_View[row] * out.m_View[row]
                    + out.m_View[row + 1] * out.m_View[row + 1] + out.m_View[row + 2] * out.m_View[row + 2];
                if (std::fabs(norm - 1.0f) > 0.03f)
                    return false;
            }
            return true;
        }

        struct Line : Packet {

            void Append(std::string_view value) {
                if (value.size() > sizeof(m_Text) - m_Size)
                    return;
                std::memcpy(m_Text + m_Size, value.data(), value.size());
                m_Size += value.size();
            }

            void Put(char value) {
                if (m_Size < sizeof(m_Text))
                    m_Text[m_Size++] = value;
            }

            template <typename T>
            void Write(T value, char separator = ' ', int base = 10) {
                Put(separator);
                const auto result = std::to_chars(m_Text + m_Size, m_Text + sizeof(m_Text), value, base);
                if (result.ec == std::errc{})
                    m_Size = result.ptr - m_Text;
            }

            void Float(float value, char separator = ' ') {
                // Les valeurs de position et de projection sont exprimées en cent-millièmes.
                const double scaled = static_cast<double>(value) * 100000;
                Write(std::isfinite(scaled) && std::fabs(scaled) < 1.0e12
                    ? static_cast<std::int64_t>(scaled) : std::int64_t{0}, separator);
            }
        };

        bool Collect(const coop::game::ActorInfo& info, void* context) {
            if (info.m_Name == nullptr || std::strncmp(info.m_Name, "RemainsWater", 12) != 0)
                return false;
            const bool bullet = std::strstr(info.m_Name, "Bullet") != nullptr;
            const bool weakPoint = std::strstr(info.m_Name, "WeakPoint") != nullptr;
            if ((!bullet && !weakPoint) || coop::game::GetActorState(info.m_Actor) != 1)
                return false;
            for (float value : info.m_Pos)
                if (!std::isfinite(value) || std::fabs(value) >= 10000.0f)
                    return false;
            auto& line = *static_cast<Line*>(context);
            if (sizeof(line.m_Text) - line.m_Size < 64)
                return true;
            // Point faible : la position de l'acteur est la base ; l'orbe a toucher porte le corps principal
            // (Actor::mMainBody, +0x190). Publie « V » avec la position du corps quand elle se lit, sinon « W ».
            float pos[3] = {info.m_Pos[0], info.m_Pos[1], info.m_Pos[2]};
            char kind = bullet ? 'B' : 'W';
            if (weakPoint) {
                std::uintptr_t body = 0;
                float mtx[12];
                if (Read(info.m_Actor + 0x190, body) && body != 0 && coop::game::GetBodyTransform(body, mtx)
                        && std::isfinite(mtx[3]) && std::isfinite(mtx[7]) && std::isfinite(mtx[11])
                        && std::fabs(mtx[3] - pos[0]) < 30.0f && std::fabs(mtx[7] - pos[1]) < 30.0f
                        && std::fabs(mtx[11] - pos[2]) < 30.0f) {
                    pos[0] = mtx[3];
                    pos[1] = mtx[7];
                    pos[2] = mtx[11];
                    kind = 'V';
                }
            }
            line.Put(' ');
            line.Put(kind);
            line.Write(info.m_Actor, ',', 16);
            for (float value : pos)
                line.Float(value, ',');
            return false;
        }

        constexpr std::uint32_t Crc32(const char* name) {
            std::uint32_t crc = 0xffffffff;
            for (; *name != '\0'; ++name) {
                crc ^= static_cast<unsigned char>(*name);
                for (int bit = 0; bit < 8; ++bit)
                    crc = (crc >> 1) ^ ((crc & 1) ? 0xedb88320u : 0u);
            }
            return ~crc;
        }

        int Flag(const std::uint32_t hash) {
            const int result = coop::flags::Query(hash);
            return result >= 0 ? (result & 1) : -1;
        }

        /*
         * Etat de Cryonis, 1.9.0 (analyse GPT Plus en lecture seule, accesseurs revérifiés dans le dump) :
         * RuneMgr = *(main+0x1e0cd40) ; visee = u8(+0x90) bit 0x10 (isRuneAiming, main+0xcc10d0) ;
         * rune choisie = s32(+0x248), 4 = Cryonis. IceMakerMgr = *(main+0x1e0cd10) ; marqueur de visee
         * u32(+0xfc) : 0 rien, 1 Freeze, 2 refuse, 3 sans cible, 4 cible brisable (tag IsRemainsWaterBullet) ;
         * recharge f32(+0x140) > 0 bloque Freeze et Shatter (main+0xb2d594). -1 : lecture impossible.
         */
        struct CryonisState {
            int m_RuneAiming = -1;
            int m_CryonisAiming = -1;
            int m_Marker = -1;
            int m_CanShatter = -1;
        };

        CryonisState ReadCryonis(const coop::game::PlayerState& player) {
            CryonisState out;
            if (player.m_PlayerActor == 0)
                return out;
            const auto base = exl::util::GetMainModuleInfo().m_Total.m_Start;
            std::uintptr_t rune = 0;
            std::uint8_t flags = 0;
            std::int32_t selected = -1;
            if (!Read(base + 0x1e0cd40, rune) || rune == 0 || !Read(rune + 0x90, flags) || !Read(rune + 0x248, selected))
                return out;
            out.m_RuneAiming = (flags & 0x10) != 0;
            out.m_CryonisAiming = out.m_RuneAiming && selected == 4;
            if (!out.m_CryonisAiming) {
                out.m_CanShatter = 0;
                return out;
            }
            std::uintptr_t ice = 0;
            std::uint32_t marker = 0;
            float cooldown = 0.0f;
            if (!Read(base + 0x1e0cd10, ice) || ice == 0 || !Read(ice + 0xfc, marker) || marker > 4)
                return out;
            out.m_Marker = static_cast<int>(marker);
            if (Read(ice + 0x140, cooldown) && std::isfinite(cooldown))
                out.m_CanShatter = marker == 4 && cooldown <= 0.0f;
            return out;
        }

        struct Press {
            std::uint64_t m_Sequence = 0;
            std::uint64_t m_Received = 0;
            std::uint64_t m_Down = 0;
            std::uint64_t m_Up = 0;
        };
        Press s_Press;
        bool s_ADown = false;
    }

    void CapturePad(std::uint64_t sequence, std::uint64_t received, bool commandedA, bool appliedA) {
        if (!g_Enabled.load(std::memory_order_relaxed) || appliedA == s_ADown)
            return;
        s_ADown = appliedA;
        if (appliedA) {
            if (commandedA)
                s_Press = {sequence, received, coop::clock::NowUs(), 0};
        } else if (s_Press.m_Sequence != 0 && s_Press.m_Up == 0) {
            s_Press.m_Up = coop::clock::NowUs();
        }
    }

    void OnFrame() {
        if (!g_Enabled.load(std::memory_order_relaxed))
            return;
        const auto now = coop::clock::NowUs();
        static std::uint64_t last = 0;
        if (now - last < 33000 || !coop::game::IsSupported())
            return;
        last = now;
        const auto stage = coop::game::ReadLoadedStage();
        coop::game::PlayerState player;
        if (stage.m_Revision == 0 || !coop::game::ReadPlayer(player))
            return;
        const bool approach = std::strcmp(stage.m_Key, "MainField") == 0
            && player.m_Pos[0] >= 3450.0f && player.m_Pos[0] <= 3890.0f
            && player.m_Pos[2] >= -390.0f && player.m_Pos[2] <= 10.0f;
        const bool interior = std::strcmp(stage.m_Key, "MainFieldDungeon/RemainsWater") == 0;
        if (!approach && !interior)
            return;

        constexpr std::uint32_t WeakFlags[] = {Crc32("Water_Relic_BreakWeakPoint1"), Crc32("Water_Relic_BreakWeakPoint2"),
            Crc32("Water_Relic_BreakWeakPoint3"), Crc32("Water_Relic_BreakWeakPoint4")};
        unsigned broken = 0;
        if (approach) {
            for (unsigned i = 0; i < 4; ++i)
                if (Flag(WeakFlags[i]) == 1)
                    broken |= 1u << i;
        }
        Camera camera;
        const bool validCamera = ReadCamera(camera);
        static Line line;
        line.m_Size = 0;
        line.m_Us = now;
        line.Append("RUTA");
        line.Write(now);
        line.Write(stage.m_Revision);
        line.Write(approach ? Flag(Crc32("Water_Relic_BattleTime")) : -1);
        line.Write(approach ? Flag(Crc32("Water_Relic_ChanceTime")) : -1);
        line.Write(broken);
        line.Write(static_cast<int>(coop::cutscene::IsEventActive()));
        for (float value : player.m_Pos)
            line.Float(value);
        line.Write(static_cast<int>(validCamera));
        line.Float(camera.m_Fovy);
        line.Float(camera.m_Aspect);
        for (float value : camera.m_View)
            line.Float(value);
        if (s_Press.m_Sequence != 0) {
            line.Append(" P");
            line.Write(s_Press.m_Sequence, ',');
            line.Write(s_Press.m_Received, ',');
            line.Write(s_Press.m_Down, ',');
            line.Write(s_Press.m_Up, ',');
        }
        const auto cryonis = ReadCryonis(player);
        line.Append(" C");
        line.Write(cryonis.m_RuneAiming, ',');
        line.Write(cryonis.m_CryonisAiming, ',');
        line.Write(cryonis.m_Marker, ',');
        line.Write(cryonis.m_CanShatter, ',');
        if (approach)
            coop::game::ForEachListedActor(Collect, &line);
        line.Put('\n');
        g_Latest.Store(line);
    }
}

#endif
