export function formatCurrency(amount) {
  return new Intl.NumberFormat('en-US', {
    style: 'currency',
    currency: 'USD',
    minimumFractionDigits: 2
  }).format(amount);
}

export function formatDate(dateString) {
  return new Date(dateString).toLocaleDateString('en-US', {
    month: 'short',
    day: 'numeric'
  });
}

export function getStatusClass(status) {
  switch (status.toLowerCase()) {
    case 'complete':
      return 'status-badge--complete';
    case 'in progress':
      return 'status-badge--in-progress';
    case 'not started':
      return 'status-badge--not-started';
    default:
      return 'status-badge--not-started';
  }
}

export function getPriorityClass(priority) {
  switch (priority.toLowerCase()) {
    case 'critical':
      return 'status--error';
    case 'high':
      return 'status--warning';
    case 'medium':
      return 'status--info';
    default:
      return 'status--info';
  }
}

export function getAutomationIcon(automation) {
  switch (automation.toLowerCase()) {
    case 'automated':
      return { icon: '🤖', className: 'automation-icon--automated' };
    case 'semi-automated':
      return { icon: '⚡', className: 'automation-icon--semi-automated' };
    case 'manual':
      return { icon: '👤', className: 'automation-icon--manual' };
    default:
      return { icon: '👤', className: 'automation-icon--manual' };
  }
}

export function getCashStatusClass(status) {
  switch (status.toLowerCase()) {
    case 'safe':
      return 'status--success';
    case 'warning':
      return 'status--warning';
    case 'critical':
      return 'status--error';
    default:
      return 'status--info';
  }
}
