/**
 * Browser notification utilities for ClimateOS
 */

export const requestNotificationPermission = async () => {
  if (!('Notification' in window)) {
    console.log('Browser does not support notifications');
    return false;
  }

  if (Notification.permission === 'granted') {
    return true;
  }

  if (Notification.permission !== 'denied') {
    const permission = await Notification.requestPermission();
    return permission === 'granted';
  }

  return false;
};

export const showPredictionNotification = (prediction) => {
  if (Notification.permission !== 'granted') {
    console.log('Notification permission not granted');
    return;
  }

  const { location_name, risk_score, risk_level, disaster_type } = prediction;

  // Determine urgency
  const isHighRisk = risk_score >= 70;
  const icon = isHighRisk ? '⚠️' : '📊';
  
  const title = isHighRisk 
    ? `🚨 HIGH RISK ALERT - ${location_name}`
    : `📊 New Prediction - ${location_name}`;

  const body = `${icon} ${risk_level} risk of ${disaster_type}
Risk Score: ${risk_score}/100
${isHighRisk ? 'Immediate action recommended!' : 'Monitoring ongoing'}`;

  const notification = new Notification(title, {
    body,
    icon: '/vite.svg', // You can replace with custom icon
    badge: '/vite.svg',
    tag: `prediction-${prediction.id}`, // Prevents duplicate notifications
    requireInteraction: isHighRisk, // Keep notification visible for high risk
    silent: !isHighRisk,
    vibrate: isHighRisk ? [200, 100, 200] : undefined,
  });

  // Click handler - could navigate to prediction details
  notification.onclick = () => {
    window.focus();
    notification.close();
    // Optional: navigate to prediction details
    console.log('Notification clicked for prediction:', prediction.id);
  };

  // Auto-close after 10 seconds for low risk
  if (!isHighRisk) {
    setTimeout(() => notification.close(), 10000);
  }

  return notification;
};

export const showAlertSentNotification = (location, alertCount = 1) => {
  if (Notification.permission !== 'granted') return;

  const notification = new Notification('✅ SMS Alert Sent', {
    body: `Alert sent to ${alertCount} recipient${alertCount > 1 ? 's' : ''} in ${location}`,
    icon: '/vite.svg',
    tag: 'alert-sent',
    silent: true,
  });

  setTimeout(() => notification.close(), 5000);
};

export const showSuppressionNotification = (reason, location) => {
  if (Notification.permission !== 'granted') return;

  const notification = new Notification('ℹ️ Alert Suppressed', {
    body: `No alert sent for ${location}. Reason: ${reason.replace(/_/g, ' ')}`,
    icon: '/vite.svg',
    tag: 'alert-suppressed',
    silent: true,
  });

  setTimeout(() => notification.close(), 5000);
};