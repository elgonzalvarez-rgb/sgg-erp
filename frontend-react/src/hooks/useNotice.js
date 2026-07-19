import { useCallback, useState } from "react";


export default function useNotice() {
  const [notice, setNotice] =
    useState(null);

  const showNotice = useCallback(
    (severity, message) => {
      setNotice({
        severity,
        message,
      });
    },
    [],
  );

  const clearNotice = useCallback(
    () => setNotice(null),
    [],
  );

  return {
    notice,
    showNotice,
    clearNotice,
  };
}
