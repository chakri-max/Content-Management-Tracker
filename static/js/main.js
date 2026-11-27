/**
 * main.js — Content Management Tracker
 * Handles: mobile sidebar, delete modal, flash auto-dismiss, date display
 */

// ── Run all setup after DOM is fully loaded ────────────────────────────────
document.addEventListener('DOMContentLoaded', function () {
  setupSidebar();
  setupDeleteModal();
  setupFlashAutoDismiss();
  renderCurrentDate();
});


// ── 1. Mobile Sidebar Toggle ───────────────────────────────────────────────
/**
 * Toggles the sidebar open/close on mobile screens.
 * Clicking outside the sidebar closes it.
 */
function setupSidebar() {
  const hamburger = document.getElementById('hamburger-btn');
  const sidebar   = document.getElementById('sidebar');
  const main      = document.getElementById('main-content');

  if (!hamburger || !sidebar) return;

  // Toggle sidebar on hamburger click
  hamburger.addEventListener('click', function () {
    sidebar.classList.toggle('open');
  });

  // Close sidebar when clicking outside of it on mobile
  main.addEventListener('click', function () {
    if (sidebar.classList.contains('open')) {
      sidebar.classList.remove('open');
    }
  });

  // Close sidebar on nav link click (mobile UX improvement)
  const navLinks = sidebar.querySelectorAll('.nav-link');
  navLinks.forEach(function (link) {
    link.addEventListener('click', function () {
      sidebar.classList.remove('open');
    });
  });
}


// ── 2. Delete Confirmation Modal ───────────────────────────────────────────
/**
 * Opens the delete confirmation modal with the correct content title and form action.
 * @param {number} contentId  - The ID of the content to delete.
 * @param {string} contentTitle - The title to show in the modal.
 */
function openDeleteModal(contentId, contentTitle) {
  const modal      = document.getElementById('delete-modal');
  const backdrop   = document.getElementById('modal-backdrop');
  const titleSpan  = document.getElementById('modal-content-title');
  const deleteForm = document.getElementById('delete-form');

  if (!modal || !deleteForm) return;

  // Set the content title in the modal message
  titleSpan.textContent = '"' + contentTitle + '"';

  // Set the form action to the correct delete URL
  deleteForm.action = '/content/' + contentId + '/delete';

  // Show modal and backdrop
  modal.classList.add('show');
  backdrop.classList.add('show');

  // Prevent body scrolling while modal is open
  document.body.style.overflow = 'hidden';
}

/**
 * Sets up all modal close interactions: Cancel button and backdrop click.
 */
function setupDeleteModal() {
  const modal    = document.getElementById('delete-modal');
  const backdrop = document.getElementById('modal-backdrop');
  const cancelBtn = document.getElementById('cancel-delete');

  if (!modal) return;

  // Close on Cancel button
  if (cancelBtn) {
    cancelBtn.addEventListener('click', closeDeleteModal);
  }

  // Close on backdrop click
  if (backdrop) {
    backdrop.addEventListener('click', closeDeleteModal);
  }

  // Close on Escape key
  document.addEventListener('keydown', function (e) {
    if (e.key === 'Escape' && modal.classList.contains('show')) {
      closeDeleteModal();
    }
  });
}

/**
 * Closes the delete confirmation modal.
 */
function closeDeleteModal() {
  const modal    = document.getElementById('delete-modal');
  const backdrop = document.getElementById('modal-backdrop');

  if (modal)    modal.classList.remove('show');
  if (backdrop) backdrop.classList.remove('show');

  // Restore body scrolling
  document.body.style.overflow = '';
}


// ── 3. Auto-dismiss Flash Messages ────────────────────────────────────────
/**
 * Automatically removes flash messages after 5 seconds with a fade animation.
 */
function setupFlashAutoDismiss() {
  const flashes = document.querySelectorAll('.flash');

  flashes.forEach(function (flash) {
    // Auto-dismiss after 5 seconds
    setTimeout(function () {
      dismissFlash(flash);
    }, 5000);
  });
}

function dismissFlash(flash) {
  if (!flash) return;
  flash.style.transition = 'opacity 0.4s ease, transform 0.4s ease';
  flash.style.opacity    = '0';
  flash.style.transform  = 'translateY(-8px)';
  setTimeout(function () {
    if (flash.parentElement) {
      flash.remove();
    }
  }, 400);
}


// ── 4. Display Current Date in Topbar ─────────────────────────────────────
/**
 * Renders the current date and time in the topbar.
 * Updates every minute so the time stays current.
 */
function renderCurrentDate() {
  const el = document.getElementById('current-date');
  if (!el) return;

  function update() {
    const now     = new Date();
    const options = { weekday: 'short', year: 'numeric', month: 'short', day: 'numeric' };
    const dateStr = now.toLocaleDateString('en-US', options);
    const timeStr = now.toLocaleTimeString('en-US', { hour: '2-digit', minute: '2-digit' });
    el.textContent = dateStr + '  ·  ' + timeStr;
  }

  update();                        // Show immediately
  setInterval(update, 60 * 1000); // Update every minute
}
