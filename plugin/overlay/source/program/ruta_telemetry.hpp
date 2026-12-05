#pragma once

#if defined(COOP_TEST_RUTA) && defined(COOP_REMOTE_PAD)
namespace coop::ruta_telemetry {
    void OnFrame();
}
#endif
