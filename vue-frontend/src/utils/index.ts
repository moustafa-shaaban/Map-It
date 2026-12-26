import { Dialog, QDialogOptions } from 'quasar';
import { errorNotification, successNotification } from './notifications';

// Define the options interface
interface ConfirmDialogOptions {
  id?: number;
  message?: string;
  title?: string;
  okLabel?: string;
  okColor?: string;
  okIcon?: string;
  cancelLabel?: string;
  /** The action to execute on confirm - can be sync or async */
  onConfirm: () => void | Promise<void>;
  /** Optional success message shown after the action succeeds */
  successMessage?: string;
  /** Optional flag to show an error notification on failure */
  showError?: boolean;
}

export function confirmDialog(options: ConfirmDialogOptions) {
  const {
    message = 'Are you sure you want to continue?',
    title = 'Confirm',
    okLabel = 'Confirm',
    okColor = 'primary',
    okIcon = 'check',
    cancelLabel = 'Cancel',
    onConfirm,
    successMessage,
    showError = true,
  } = options;

  const dialogOptions: QDialogOptions = {
    title,
    color: 'primary',
    message,
    cancel: {
      label: cancelLabel,
      color: 'grey-7',
      flat: true,
      icon: 'close',
    },
    persistent: true,
    ok: {
      label: okLabel,
      color: okColor,
      icon: okIcon,
    },
  };

  Dialog.create(dialogOptions).onOk(async () => {
    try {
      await onConfirm();
      if (successMessage) {
        successNotification(successMessage);
      }
    } catch (error: unknown) {
      if (showError) {
        const errMsg = error instanceof Error ? error.message : 'An unknown error occurred';
        errorNotification(errMsg);
      }
    }
  });
}