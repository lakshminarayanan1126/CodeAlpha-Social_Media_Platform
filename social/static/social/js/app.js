/* ==========================================================================
   THEME MANAGER & UTILS
   ========================================================================== */
function toggleTheme() {
    const currentTheme = document.documentElement.getAttribute("data-theme");
    const newTheme = currentTheme === "dark" ? "light" : "dark";
    document.documentElement.setAttribute("data-theme", newTheme);
    localStorage.setItem("theme", newTheme);
}

document.addEventListener("DOMContentLoaded", () => {
    // Desktop Theme Toggle
    const themeBtn = document.getElementById("theme-toggle-btn");
    if (themeBtn) {
        themeBtn.addEventListener("click", toggleTheme);
    }

    // Auto-dismiss Django notifications after 4 seconds
    const toasts = document.querySelectorAll(".toast");
    toasts.forEach(toast => {
        setTimeout(() => {
            toast.style.opacity = '0';
            toast.style.transform = 'translateX(100%)';
            toast.style.transition = 'all 0.4s ease';
            setTimeout(() => toast.remove(), 400);
        }, 4000);
    });

    // Close menus when clicking outside
    document.addEventListener("click", () => {
        document.querySelectorAll(".dropdown-menu").forEach(menu => menu.classList.remove("active"));
    });

    // Register Create Post Modals triggers
    setupPostModals();

    // Initialize Infinite Scrolling
    setupInfiniteScroll();
});

// Create dynamic client-side toasts
function showToast(message, type = "info") {
    const container = document.getElementById("toast-container") || createToastContainer();
    const toast = document.createElement("div");
    toast.className = `toast toast-${type}`;
    
    let icon = "fa-circle-info";
    if (type === "success") icon = "fa-circle-check";
    if (type === "error") icon = "fa-circle-xmark";

    toast.innerHTML = `
        <i class="fa-solid ${icon}"></i>
        <span class="toast-message">${message}</span>
        <button class="toast-close" onclick="this.parentElement.remove()">&times;</button>
    `;
    
    container.appendChild(toast);
    setTimeout(() => {
        toast.style.opacity = '0';
        toast.style.transform = 'translateX(100%)';
        toast.style.transition = 'all 0.4s ease';
        setTimeout(() => toast.remove(), 400);
    }, 4000);
}

function createToastContainer() {
    const container = document.createElement("div");
    container.id = "toast-container";
    container.className = "toast-container";
    document.body.appendChild(container);
    return container;
}

// Dropdowns
function toggleDropdown(btn) {
    event.stopPropagation();
    const menu = btn.nextElementSibling;
    document.querySelectorAll(".dropdown-menu").forEach(m => {
        if (m !== menu) m.classList.remove("active");
    });
    menu.classList.toggle("active");
}

/* ==========================================================================
   GLOBAL CREATE POST MODAL DIALOG
   ========================================================================== */
function setupPostModals() {
    const overlay = document.getElementById("global-post-modal");
    const closeBtn = document.getElementById("close-post-modal");
    const triggers = document.querySelectorAll(".open-post-modal-trigger");

    if (!overlay) return;

    triggers.forEach(t => {
        t.addEventListener("click", (e) => {
            e.preventDefault();
            overlay.classList.add("active");
        });
    });

    closeBtn.addEventListener("click", () => {
        overlay.classList.remove("active");
    });

    overlay.addEventListener("click", (e) => {
        if (e.target === overlay) {
            overlay.classList.remove("active");
        }
    });

    // Upload zone preview
    const fileInput = document.getElementById("modal-file-input");
    const uploadZone = document.getElementById("modal-upload-zone");
    const previewContainer = document.getElementById("modal-image-preview-container");

    if (uploadZone && fileInput) {
        uploadZone.addEventListener("click", () => fileInput.click());
        
        fileInput.addEventListener("change", (e) => {
            previewContainer.innerHTML = "";
            const files = e.target.files;
            if (files.length > 0) {
                previewContainer.style.display = "flex";
                for (let i = 0; i < files.length; i++) {
                    const reader = new FileReader();
                    reader.onload = (event) => {
                        const wrapper = document.createElement("div");
                        wrapper.className = "preview-img-wrapper";
                        wrapper.innerHTML = `
                            <img src="${event.target.result}" class="preview-img">
                            <button type="button" class="preview-remove" onclick="removeSelectedImage(this, ${i})">&times;</button>
                        `;
                        previewContainer.appendChild(wrapper);
                    };
                    reader.readAsDataURL(files[i]);
                }
            } else {
                previewContainer.style.display = "none";
            }
        });
    }

    // Emoji trigger in Modal
    const emojiBtn = document.getElementById("emoji-picker-btn");
    const emojiPopover = document.getElementById("emoji-popover");
    if (emojiBtn && emojiPopover) {
        emojiBtn.addEventListener("click", (e) => {
            e.stopPropagation();
            emojiPopover.classList.toggle("active");
        });
        document.addEventListener("click", () => emojiPopover.classList.remove("active"));
    }
}

function removeSelectedImage(btn, index) {
    const container = btn.closest(".image-preview-container");
    btn.parentElement.remove();
    if (container.children.length === 0) {
        container.style.display = "none";
        document.getElementById("modal-file-input").value = "";
    }
}

function insertEmoji(emoji) {
    const textarea = document.querySelector(".modal-textarea");
    textarea.value += emoji;
    textarea.focus();
}

/* ==========================================================================
   CAROUSEL/SLIDER MECHANICS
   ========================================================================== */
function changeSlide(btn, direction) {
    const slider = btn.closest(".post-media-slider");
    const slides = slider.querySelectorAll(".post-slide");
    const indicators = slider.querySelectorAll(".indicator");
    
    let activeIdx = 0;
    slides.forEach((slide, idx) => {
        if (slide.classList.contains("active")) {
            activeIdx = idx;
        }
    });

    slides[activeIdx].classList.remove("active");
    if (indicators[activeIdx]) indicators[activeIdx].classList.remove("active");

    let newIdx = activeIdx + direction;
    if (newIdx >= slides.length) newIdx = 0;
    if (newIdx < 0) newIdx = slides.length - 1;

    slides[newIdx].classList.add("active");
    if (indicators[newIdx]) indicators[newIdx].classList.add("active");
}

/* ==========================================================================
   AJAX TIMELINE LIKES, SAVES, & FOLLOWS
   ========================================================================== */
function getCookie(name) {
    let cookieValue = null;
    if (document.cookie && document.cookie !== '') {
        const cookies = document.cookie.split(';');
        for (let i = 0; i < cookies.length; i++) {
            const cookie = cookies[i].trim();
            if (cookie.substring(0, name.length + 1) === (name + '=')) {
                cookieValue = decodeURIComponent(cookie.substring(name.length + 1));
                break;
            }
        }
    }
    return cookieValue;
}

function likePost(postId, btn) {
    const csrfToken = getCookie("csrftoken");
    fetch(`/post/${postId}/like/`, {
        method: "POST",
        headers: {
            "X-CSRFToken": csrfToken,
            "X-Requested-With": "XMLHttpRequest"
        }
    })
    .then(res => res.json())
    .then(data => {
        const countLabel = document.getElementById(`likes-count-${postId}`);
        if (data.liked) {
            btn.classList.add("liked");
            btn.querySelector("i").className = "fa-solid fa-heart active-icon";
            // Flash mini popping animation
            btn.style.transform = "scale(1.3)";
            setTimeout(() => btn.style.transform = "none", 200);
        } else {
            btn.classList.remove("liked");
        }
        if (countLabel) countLabel.innerText = `${data.likes_count} likes`;
    })
    .catch(err => console.error("Error liking post:", err));
}

function savePost(postId, btn) {
    const csrfToken = getCookie("csrftoken");
    fetch(`/post/${postId}/save/`, {
        method: "POST",
        headers: {
            "X-CSRFToken": csrfToken,
            "X-Requested-With": "XMLHttpRequest"
        }
    })
    .then(res => res.json())
    .then(data => {
        if (data.saved) {
            btn.classList.add("saved");
            btn.querySelector("i").className = "fa-solid fa-bookmark active-icon";
            showToast("Post bookmarked successfully", "success");
        } else {
            btn.classList.remove("saved");
            showToast("Removed from bookmarks", "info");
        }
    })
    .catch(err => console.error("Error saving post:", err));
}

function sharePost(postId, path) {
    const shareUrl = window.location.origin + path;
    navigator.clipboard.writeText(shareUrl)
    .then(() => {
        showToast("Link copied to clipboard!", "success");
    })
    .catch(() => {
        showToast("Failed to copy link.", "error");
    });
}

// Suggested Follow buttons AJAX
document.addEventListener("click", (e) => {
    if (e.target.classList.contains("follow-btn")) {
        const btn = e.target;
        const username = btn.getAttribute("data-username");
        const csrfToken = getCookie("csrftoken");

        fetch(`/user/${username}/follow/`, {
            method: "POST",
            headers: {
                "X-CSRFToken": csrfToken,
                "X-Requested-With": "XMLHttpRequest"
            }
        })
        .then(res => res.json())
        .then(data => {
            if (data.success) {
                if (data.following) {
                    btn.innerText = "Following";
                    btn.classList.remove("btn-primary");
                    btn.classList.add("btn-outline");
                    showToast(`Started following @${username}`, "success");
                } else {
                    btn.innerText = "Follow";
                    btn.classList.remove("btn-outline");
                    btn.classList.add("btn-primary");
                    showToast(`Unfollowed @${username}`, "info");
                }
            }
        });
    }
});

/* ==========================================================================
   AJAX COMMENT POST & DELETE
   ========================================================================== */
function postComment(event, postId) {
    event.preventDefault();
    const input = document.getElementById(`comment-input-${postId}`);
    const text = input.value.trim();
    if (!text) return;

    const csrfToken = getCookie("csrftoken");
    const formData = new FormData();
    formData.append("text", text);

    fetch(`/post/${postId}/comment/`, {
        method: "POST",
        headers: {
            "X-CSRFToken": csrfToken,
            "X-Requested-With": "XMLHttpRequest"
        },
        body: formData
    })
    .then(res => res.json())
    .then(data => {
        if (data.success) {
            input.value = "";
            
            // Build comment element and append
            const commentList = document.getElementById(`comments-list-${postId}`);
            const emptyLabel = document.getElementById("empty-comments-label");
            if (emptyLabel) emptyLabel.remove();

            const row = document.createElement("div");
            row.className = "comment-row";
            row.id = `comment-row-${data.comment_id}`;
            row.innerHTML = `
                <img src="${data.avatar_url}" alt="Avatar" class="avatar-xs">
                <div class="comment-text-block">
                    <p class="comment-content">
                        <strong>${data.author}</strong> ${data.text}
                    </p>
                    <span class="comment-time">Just now</span>
                </div>
                <button class="comment-delete-btn" onclick="deleteComment(${data.comment_id}, ${postId})" title="Delete comment">
                    <i class="fa-regular fa-trash-can"></i>
                </button>
            `;
            commentList.appendChild(row);
            
            // Update comments count label
            const commentsCountVal = document.getElementById(`comments-count-${postId}`);
            if (commentsCountVal) {
                commentsCountVal.innerText = `${data.comments_count} comments`;
            }
            showToast("Comment posted!", "success");
        } else {
            showToast("Failed to post comment.", "error");
        }
    })
    .catch(err => console.error("Error creating comment:", err));
}

function deleteComment(commentId, postId) {
    if (!confirm("Delete comment?")) return;
    const csrfToken = getCookie("csrftoken");
    
    fetch(`/comment/${commentId}/delete/`, {
        method: "POST",
        headers: {
            "X-CSRFToken": csrfToken,
            "X-Requested-With": "XMLHttpRequest"
        }
    })
    .then(res => res.json())
    .then(data => {
        if (data.success) {
            const row = document.getElementById(`comment-row-${commentId}`);
            if (row) {
                row.style.opacity = '0';
                setTimeout(() => row.remove(), 300);
            }
            const commentsCountVal = document.getElementById(`comments-count-${postId}`);
            if (commentsCountVal) {
                commentsCountVal.innerText = `${data.comments_count} comments`;
            }
            showToast("Comment deleted", "info");
        }
    })
    .catch(err => console.error("Error deleting comment:", err));
}

function focusCommentInput(postId) {
    const input = document.getElementById(`comment-input-${postId}`);
    if (input) input.focus();
}

/* ==========================================================================
   INFINITE SCROLL TIMELINE FEED
   ========================================================================== */
function setupInfiniteScroll() {
    const container = document.getElementById("timeline-container");
    const loader = document.getElementById("scroll-loader");
    const endMsg = document.getElementById("feed-end-message");

    if (!container || !loader) return;

    let pageNum = 1;
    let loading = false;
    let outOfPosts = false;

    // Use Intersection Observer for highly performant scroll checking
    const observer = new IntersectionObserver((entries) => {
        if (entries[0].isIntersecting && !loading && !outOfPosts) {
            loadNextPage();
        }
    }, { rootMargin: "100px" });

    observer.observe(loader);
    loader.style.display = "block"; // Make spinner visible to let observer match

    function loadNextPage() {
        loading = true;
        pageNum++;
        
        fetch(`/?page=${pageNum}`, {
            headers: {
                "X-Requested-With": "XMLHttpRequest"
            }
        })
        .then(res => {
            if (res.status === 404) {
                outOfPosts = true;
                loader.style.display = "none";
                endMsg.style.display = "flex";
                return null;
            }
            return res.text();
        })
        .then(html => {
            if (html && html.trim()) {
                const tempDiv = document.createElement("div");
                tempDiv.innerHTML = html;
                
                // Append nodes directly
                while (tempDiv.firstChild) {
                    container.appendChild(tempDiv.firstChild);
                }
                
                loading = false;
            } else if (html !== null) {
                outOfPosts = true;
                loader.style.display = "none";
                endMsg.style.display = "flex";
            }
        })
        .catch(err => {
            console.error("Error fetching page:", err);
            loading = false;
        });
    }
}
