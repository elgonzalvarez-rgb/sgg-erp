import {
  createContext,
  useCallback,
  useContext,
  useEffect,
  useMemo,
  useState,
} from "react";

import { useAuth } from "../context/AuthContext";
import {
  DEFAULT_FAVORITE_IDS,
  getModuleById,
  MODULE_CATALOG,
} from "./moduleCatalog";


const UXContext = createContext(null);

const STORAGE_VERSION = 1;
const MAX_RECENT = 8;
const MAX_ACTIVITY = 16;


function safeParse(
  rawValue,
  fallback,
) {
  if (!rawValue) {
    return fallback;
  }

  try {
    return JSON.parse(rawValue);
  } catch {
    return fallback;
  }
}


function userStorageKey(usuario) {
  const identity =
    usuario?.id ||
    usuario?.correo ||
    usuario?.email ||
    usuario?.nombre ||
    "anonymous";

  return `sgg_ux_v${STORAGE_VERSION}_${String(
    identity,
  )
    .trim()
    .toLowerCase()
    .replace(
      /[^a-z0-9_-]+/g,
      "_",
    )}`;
}


function initialState() {
  return {
    favoriteIds: [
      ...DEFAULT_FAVORITE_IDS,
    ],
    recentModuleIds: [],
    activity: [],
    commandPaletteOpen: false,
  };
}


export function UXProvider({
  children,
}) {
  const {
    usuario,
    hasPermission,
  } = useAuth();

  const [state, setState] =
    useState(initialState);
  const [hydrated, setHydrated] =
    useState(false);

  const storageKey = useMemo(
    () => userStorageKey(usuario),
    [usuario],
  );

  useEffect(() => {
    const saved = safeParse(
      localStorage.getItem(
        storageKey,
      ),
      initialState(),
    );

    setState({
      ...initialState(),
      ...saved,
      commandPaletteOpen: false,
    });
    setHydrated(true);
  }, [storageKey]);

  useEffect(() => {
    if (!hydrated) {
      return;
    }

    const {
      commandPaletteOpen,
      ...persistentState
    } = state;

    localStorage.setItem(
      storageKey,
      JSON.stringify(
        persistentState,
      ),
    );
  }, [
    hydrated,
    state,
    storageKey,
  ]);

  const availableModules =
    useMemo(
      () =>
        MODULE_CATALOG.filter(
          (module) =>
            !module.permission ||
            hasPermission(
              module.permission,
            ),
        ),
      [hasPermission],
    );

  const availableIds = useMemo(
    () =>
      new Set(
        availableModules.map(
          (module) => module.id,
        ),
      ),
    [availableModules],
  );

  const favoriteModules =
    useMemo(
      () =>
        state.favoriteIds
          .filter((id) =>
            availableIds.has(id),
          )
          .map(getModuleById)
          .filter(Boolean),
      [
        availableIds,
        state.favoriteIds,
      ],
    );

  const recentModules = useMemo(
    () =>
      state.recentModuleIds
        .filter((id) =>
          availableIds.has(id),
        )
        .map(getModuleById)
        .filter(Boolean),
    [
      availableIds,
      state.recentModuleIds,
    ],
  );

  const toggleFavorite =
    useCallback((moduleId) => {
      setState((current) => {
        const exists =
          current.favoriteIds.includes(
            moduleId,
          );

        return {
          ...current,
          favoriteIds: exists
            ? current.favoriteIds.filter(
                (id) =>
                  id !== moduleId,
              )
            : [
                ...current.favoriteIds,
                moduleId,
              ],
        };
      });
    }, []);

  const replaceFavorites =
    useCallback((moduleIds) => {
      setState((current) => ({
        ...current,
        favoriteIds: [
          ...new Set(moduleIds),
        ],
      }));
    }, []);

  const resetExperience =
    useCallback(() => {
      setState(initialState());
    }, []);

  const openCommandPalette =
    useCallback(() => {
      setState((current) => ({
        ...current,
        commandPaletteOpen: true,
      }));
    }, []);

  const closeCommandPalette =
    useCallback(() => {
      setState((current) => ({
        ...current,
        commandPaletteOpen: false,
      }));
    }, []);

  const registerModuleVisit =
    useCallback(
      (module, pathname) => {
        if (!module) {
          return;
        }

        const now =
          new Date().toISOString();

        setState((current) => {
          const recentModuleIds = [
            module.id,
            ...current.recentModuleIds.filter(
              (id) =>
                id !== module.id,
            ),
          ].slice(0, MAX_RECENT);

          const latest =
            current.activity[0];

          const activity =
            latest?.moduleId ===
              module.id &&
            latest?.pathname ===
              pathname
              ? current.activity
              : [
                  {
                    id: `${Date.now()}-${module.id}`,
                    type:
                      "module_visit",
                    moduleId:
                      module.id,
                    title:
                      module.title,
                    pathname,
                    occurredAt: now,
                  },
                  ...current.activity,
                ].slice(
                  0,
                  MAX_ACTIVITY,
                );

          return {
            ...current,
            recentModuleIds,
            activity,
          };
        });
      },
      [],
    );

  const value = useMemo(
    () => ({
      hydrated,
      availableModules,
      favoriteModules,
      favoriteIds:
        state.favoriteIds,
      recentModules,
      activity: state.activity,
      commandPaletteOpen:
        state.commandPaletteOpen,
      toggleFavorite,
      replaceFavorites,
      resetExperience,
      openCommandPalette,
      closeCommandPalette,
      registerModuleVisit,
    }),
    [
      hydrated,
      availableModules,
      favoriteModules,
      recentModules,
      state.activity,
      state.commandPaletteOpen,
      state.favoriteIds,
      toggleFavorite,
      replaceFavorites,
      resetExperience,
      openCommandPalette,
      closeCommandPalette,
      registerModuleVisit,
    ],
  );

  return (
    <UXContext.Provider
      value={value}
    >
      {children}
    </UXContext.Provider>
  );
}


export function useUX() {
  const context =
    useContext(UXContext);

  if (!context) {
    throw new Error(
      "useUX debe usarse dentro de UXProvider",
    );
  }

  return context;
}
