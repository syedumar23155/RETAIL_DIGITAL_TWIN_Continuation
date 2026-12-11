/**
 * Captures the last uncaught server-side error so server.ts can log the
 * real cause when h3 swallows an SSR throw into a generic 500 JSON body.
 */
let lastCapturedError: unknown = null;

if (typeof process !== "undefined" && process.on) {
  process.on("uncaughtException", (error) => {
    lastCapturedError = error;
  });
  process.on("unhandledRejection", (reason) => {
    lastCapturedError = reason;
  });
}

export function captureError(error: unknown) {
  lastCapturedError = error;
}

export function consumeLastCapturedError(): unknown {
  const error = lastCapturedError;
  lastCapturedError = null;
  return error;
}
