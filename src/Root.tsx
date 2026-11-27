import React from "react";
import { Composition } from "remotion";
import { HolaMundo } from "./HolaMundo";

export const RemotionRoot: React.FC = () => {
  return (
    <Composition
      id="HolaMundo"
      component={HolaMundo}
      durationInFrames={90}
      fps={30}
      width={1080}
      height={1080}
      defaultProps={{ titulo: "Hola desde Remotion" }}
    />
  );
};
