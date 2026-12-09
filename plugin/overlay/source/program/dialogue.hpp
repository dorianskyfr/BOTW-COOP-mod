#pragma once

#include "cutscene.hpp"
#include "seqvalue.hpp"
#include "session.hpp"

/*
 * Conversations de PNJ partagées, première étape : annonce au partenaire.
 *
 * Le crochet des demandes d'événement (cutscene.cpp, main+0x110d1b8) transmet ici chaque événement
 * accepté par le jeu local. Une conversation engagée (dialogue_rules.hpp) est annoncée au partenaire
 * par la ligne TALK <flowchart> <point d'entrée> ; le relais la retransmet en TALK <joueur> ... et un
 * module plus ancien l'ignore (protocole 7 inchangé). Chez le partenaire, un bandeau indique à quel
 * PNJ l'autre parle et à quelle distance. Aucun événement natif n'est demandé chez le partenaire : ses
 * drapeaux de quête et ses PNJ ne changent pas.
 * Réglage dialogue=0 : rien n'est annoncé ni affiché.
 */
namespace coop::dialogue {

    /* Fil du jeu, depuis le crochet des événements. */
    void OnLocalEvent(const char* flow, const char* entry, bool accepted, bool replay);
    void OnLocalLine(const char* file, const char* label);

    /* Fil du jeu, à chaque image : bandeaux des conversations du partenaire. */
    void OnFrame();

    /* Fil du jeu -> fil réseau ; fil réseau -> fil du jeu. m_Event = flowchart, m_Entry = point d'entrée. */
    inline coop::cutscene::DemoQueue g_Outgoing;
    inline coop::cutscene::DemoQueue g_Incoming;

    struct Line {
        std::uint64_t m_Stage = 0;
        std::uint64_t m_SeenAt = 0;
        coop::session::SpatialScope m_Scope {};
        unsigned m_Conversation = 0;
        unsigned m_Page = 0;
        int m_From = 0;
        char m_Bank[48] = {};
        char m_Label[48] = {};
    };
    inline coop::SeqValue<Line> g_LocalLine;
    inline coop::SeqValue<Line> g_RemoteLine;

    struct Spectator {
        std::uint64_t m_At = 0;
        unsigned m_Conversation = 0;
        unsigned m_Page = 0;
        unsigned m_Mode = 0;
        int m_From = 0;
        char m_Text[513] = {};
    };
    inline coop::SeqValue<Spectator> g_Spectator;
}
