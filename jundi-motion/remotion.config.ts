import { Config } from "@remotion/cli/config";

Config.setVideoImageFormat("jpeg");
Config.setJpegQuality(92);
Config.setCodec("h264");
Config.setPixelFormat("yuv420p");
Config.setCrf(18);
// فلاتر CSS ثقيلة (حبيبات/ضبابية) — نخفّف التوازي حتى لا ينفد الذاكرة
Config.setConcurrency(4);
