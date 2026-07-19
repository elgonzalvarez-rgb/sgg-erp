import { useEffect } from "react";
import { useLocation } from "react-router-dom";

import { useUX } from "./UXContext";
import {
  getModuleByPath,
} from "./moduleCatalog";


export default function RouteExperienceTracker() {
  const location = useLocation();
  const {
    registerModuleVisit,
  } = useUX();

  useEffect(() => {
    const module = getModuleByPath(
      location.pathname,
    );

    registerModuleVisit(
      module,
      location.pathname,
    );
  }, [
    location.pathname,
    registerModuleVisit,
  ]);

  return null;
}
