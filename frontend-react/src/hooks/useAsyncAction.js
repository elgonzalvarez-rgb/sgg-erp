import {
  useCallback,
  useState,
} from "react";

import {
  getApiErrorMessage,
} from "../utils/apiErrors";


export default function useAsyncAction({
  onSuccess,
  onError,
} = {}) {
  const [running, setRunning] =
    useState(false);

  const execute = useCallback(
    async (
      action,
      {
        successMessage,
        fallbackError,
      } = {},
    ) => {
      setRunning(true);

      try {
        const result = await action();

        if (onSuccess) {
          await onSuccess(
            result,
            successMessage,
          );
        }

        return result;
      } catch (error) {
        if (onError) {
          onError(
            getApiErrorMessage(
              error,
              fallbackError,
            ),
            error,
          );
        }

        throw error;
      } finally {
        setRunning(false);
      }
    },
    [onError, onSuccess],
  );

  return {
    running,
    execute,
  };
}
