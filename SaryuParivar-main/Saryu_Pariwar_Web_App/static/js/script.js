if ($.fn.owlCarousel) {
$('.home-hero-slider').owlCarousel({
    loop: true,
    margin: 16,
    nav: false,
    dots: true,
    autoplay: true,
    autoplayTimeout: 3200,
    autoplayHoverPause: true,
    smartSpeed: 650,
    slideBy: 1,
    responsive: {
        0: {
            items: 1,
            margin: 12
        },
        640: {
            items: 2,
            margin: 14
        },
        992: {
            items: 2,
            margin: 18
        }
    }
});
$('.gallery-slider').owlCarousel({
    loop:true,
    margin:16,
    nav:true,
    navText:['&#10094;', '&#10095;'],
    dots:false,
    autoplay:true,
    autoplayTimeout:3500,
    autoplayHoverPause:true,
    responsive:{
        0:{
            items:1
        },
        768:{
            items:2
        }
    }
});
$('.testimonial-slider').owlCarousel({
    loop:true,
    margin:10,
    nav:true,
    dots:false,
    autoplay:true,
    autoplayTimeout:1000,
    autoplayHoverPause:true,
    responsive:{
        0:{
            items:1
        },
        560:{
            items:2
        },
        768:{
            items:3
        }
    }
});
}
// const toggleButton = document.getElementById('toggleButton');
// const hiddenDiv = document.getElementById('hiddenDiv');
// toggleButton.addEventListener('click', function() {
//     hiddenDiv.classList.toggle('hidden');
//     hiddenDiv.classList.toggle('opacity-0');
//     if (!hiddenDiv.classList.contains('hidden')) {
//         hiddenDiv.classList.add('opacity-100')
//     }
// });

if ($.fn.metisMenu) {
    $("#menu").metisMenu();
}

/* Soft click ripples on primary interactive controls */
document.addEventListener("click", function (event) {
    var target = event.target.closest(
        ".neo-nav a, .btn-brand, button.bg-orange-600, a.bg-orange-600, button[class*='rounded'], a[class*='rounded-xl'], a[class*='rounded-2xl'], a[class*='rounded-3xl'], a[class*='rounded-lg']"
    );
    if (!target || window.matchMedia("(prefers-reduced-motion: reduce)").matches) return;
    var style = window.getComputedStyle(target);
    if (style.position === "static") target.style.position = "relative";
    target.style.overflow = "hidden";
    var ripple = document.createElement("span");
    ripple.className = "brand-ripple";
    var rect = target.getBoundingClientRect();
    ripple.style.left = (event.clientX - rect.left) + "px";
    ripple.style.top = (event.clientY - rect.top) + "px";
    target.appendChild(ripple);
    setTimeout(function () { ripple.remove(); }, 560);
}, true);

/* Desktop default: collapsed sidebar; expands only while hovered */
function applySidebarDefault() {
    if (window.innerWidth >= 992) {
        $(".wrapper").addClass("active");
        $(".wrapper").removeClass("nav-open");
        $("#collapsed-submenu").remove();
    } else {
        $(".wrapper").removeClass("active");
    }
}
$(applySidebarDefault);
$(window).on("resize", applySidebarDefault);

/* Push page content when collapsed sidebar is hovered/opened */
$(document).on("mouseenter", ".wrapper.active .sidebar_wrapper", function () {
    $(".wrapper").addClass("sidebar-open");
});
$(document).on("mouseleave", ".wrapper.active .sidebar_wrapper", function () {
    $(".wrapper").removeClass("sidebar-open");
});

$(document).on("click", "#btn, #mobile-toggle", function (event) {
    event.preventDefault();
    if (window.innerWidth < 992) {
        $(".wrapper").toggleClass("nav-open");
    } else {
        /* Pin open / return to hover-collapse mode */
        $(".wrapper").toggleClass("active");
        $(".wrapper").removeClass("sidebar-open");
    }
});
$(document).on("click", ".sidebar_wrapper a", function () {
    if (window.innerWidth < 992) {
        $(".wrapper").removeClass("nav-open");
    }
});
$(document).on("click", ".wrapper.active .has-arrow", function (event) {
    event.preventDefault();
    event.stopPropagation();
    var link = this;
    var open = document.getElementById("collapsed-submenu");
    if (open && open.getAttribute("data-for") === "matrimonial") {
        open.remove();
        return;
    }
    if (open) open.remove();
    var box = document.createElement("div");
    box.id = "collapsed-submenu";
    box.setAttribute("data-for", "matrimonial");
    $(this).next(".mm-collapse").find("a").each(function () {
        var item = document.createElement("a");
        item.href = this.href;
        item.textContent = $(this).text().replace(/\s+/g, " ").trim();
        box.appendChild(item);
    });
    document.body.appendChild(box);
    var rect = link.getBoundingClientRect();
    box.style.left = (rect.right + 8) + "px";
    box.style.top = rect.top + "px";
});
$(document).on("click", function (event) {
    if (!$(event.target).closest("#collapsed-submenu, .has-arrow").length) {
        $("#collapsed-submenu").remove();
    }
});

/* Mobile / APK Slim Top Bar + Full Bottom Navigation Bar */
$(function () {
    var wrapper = document.querySelector(".wrapper");
    var sidebar = document.querySelector(".sidebar_wrapper");
    if (!wrapper || !sidebar) return;

    if (!document.querySelector(".sp-mobile-topbar")) {
        var logoImg = sidebar.querySelector(".logo");
        var logoSrc = logoImg ? logoImg.getAttribute("src") : "/static/images/saryu-parivar-logo.png";
        var langToggle = sidebar.querySelector("[data-lang-toggle]");
        var logoutLink = sidebar.querySelector('a[href*="logout"]');
        var logoutHref = logoutLink ? logoutLink.getAttribute("href") : "/logout/";

        var topbar = document.createElement("div");
        topbar.className = "sp-mobile-topbar";
        topbar.innerHTML =
            '<a href="/dashboard/" class="sp-mobile-topbar__logo"><img src="' + logoSrc + '" alt="Saryu Parivar"></a>' +
            '<div class="sp-mobile-topbar__actions"></div>';

        var actions = topbar.querySelector(".sp-mobile-topbar__actions");
        if (langToggle) {
            var clonedLang = langToggle.cloneNode(true);
            clonedLang.addEventListener("click", function () {
                if (window.SaryuI18n && window.SaryuI18n.toggleLang) {
                    window.SaryuI18n.toggleLang();
                }
            });
            actions.appendChild(clonedLang);
        }
        var outA = document.createElement("a");
        outA.href = logoutHref;
        outA.className = "sp-mobile-logout";
        outA.innerHTML = '<i class="bx bx-log-out-circle"></i><span>Logout</span>';
        actions.appendChild(outA);

        document.body.appendChild(topbar);
        if (window.SaryuI18n && window.SaryuI18n.apply) {
            window.SaryuI18n.apply();
        }
    }

    if (!document.querySelector(".sp-bottom-nav")) {
        var path = window.location.pathname;
        var hasManage = !!sidebar.querySelector('a[href*="/manage"]');

        var items = [
            { href: "/dashboard/", icon: "bxs-home-circle", label: "Home", active: path === "/dashboard/" || path === "/dashboard/home/" },
            { href: "/dashboard/matrimonial/", icon: "bxs-heart", label: "Matrimonial", active: path.indexOf("/dashboard/matrimonial") === 0 || path.indexOf("/dashboard/my_profile") === 0 },
            { href: "/dashboard/newspaper/", icon: "bxs-news", label: "Newspaper", active: path.indexOf("/dashboard/newspaper") === 0 },
            { href: "/dashboard/directory/", icon: "bxs-contact", label: "Directory", active: path.indexOf("/dashboard/directory") === 0 },
            { href: "/dashboard/jobs/", icon: "bxs-briefcase", label: "Jobs", active: path.indexOf("/dashboard/jobs") === 0 },
            { href: "/dashboard/onboarding/", icon: "bxs-user-plus", label: "Invite", active: path.indexOf("/dashboard/onboarding") === 0 },
            { href: "/account/", icon: "bxs-user-circle", label: "Profile", active: path.indexOf("/account") === 0 }
        ];
        if (hasManage) {
            items.push({ href: "/dashboard/manage/", icon: "bxs-dashboard", label: "Manage", active: path.indexOf("/dashboard/manage") === 0 });
        }

        var nav = document.createElement("nav");
        nav.className = "sp-bottom-nav";
        nav.setAttribute("aria-label", "Mobile navigation");
        nav.innerHTML = items.map(function (it) {
            return '<a href="' + it.href + '" class="sp-bottom-nav__item ' + (it.active ? 'is-active' : '') + '"><i class="bx ' + it.icon + '"></i><span>' + it.label + '</span></a>';
        }).join("");
        document.body.appendChild(nav);

        var activeEl = nav.querySelector(".sp-bottom-nav__item.is-active");
        if (activeEl && activeEl.scrollIntoView) {
            activeEl.scrollIntoView({ inline: "center", block: "nearest" });
        }
    }
});