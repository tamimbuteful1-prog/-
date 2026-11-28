import "./fonts";
import React from "react";
import { Composition } from "remotion";
import { theme } from "./theme";
import { JundiDemo } from "./scenes/JundiDemo";

export const RemotionRoot: React.FC = () => (
  <>
    <Composition
      id="JundiDemo"
      component={JundiDemo}
      durationInFrames={450}
      fps={theme.format.fps}
      width={theme.format.width}
      height={theme.format.height}
    />
  </>
);
