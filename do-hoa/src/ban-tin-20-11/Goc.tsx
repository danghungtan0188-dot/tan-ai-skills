import React from "react";
import { Composition } from "remotion";
import { FPS } from "../chung";
import { BanTin, Moc } from "./BanTin";

const MAC_DINH: Moc = { moDau: 25, intro: 5.5, ketBd: 60, tong: 65, uoc: 0, cau: [] };

export const Goc: React.FC = () => (
  <Composition
    id="Than"
    component={BanTin}
    width={1920}
    height={1080}
    fps={FPS}
    durationInFrames={FPS * 30}
    defaultProps={MAC_DINH}
    calculateMetadata={({ props }) => ({
      durationInFrames: Math.round((props.ketBd - props.moDau - props.intro) * FPS),
      defaultPixelFormat: "yuv420p",
      defaultVideoImageFormat: "png",
    })}
  />
);
