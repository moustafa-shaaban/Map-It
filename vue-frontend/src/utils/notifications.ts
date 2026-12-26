import { Notify } from "quasar";

export function successNotification(message: string) {
  Notify.create({
    type: "positive",
    message,
    position: "top-right",
    timeout: 3000,
    progress: true,
    actions: [{ icon: "close", color: "white" }],
  });
}

export function errorNotification(message: string) {
  Notify.create({
    type: "negative",
    message,
    position: "top",
    timeout: 5000,
    progress: true,
    actions: [{ icon: "close", color: "white" }],
  });
}

export function warningNotification(message: string) {
  Notify.create({
    type: "warning",
    message,
    position: "top",
    timeout: 4000,
    progress: true,
  });
}

export function infoNotification(message: string) {
  Notify.create({
    type: "info",
    message,
    position: "top",
    timeout: 4000,
    progress: true,
  });
}