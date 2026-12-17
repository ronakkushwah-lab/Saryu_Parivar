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

/* Mobile / APK Bottom Navigation Bar + Drawer Backdrop */
$(function () {
    var wrapper = document.querySelector(".wrapper");
    var sidebar = document.querySelector(".sidebar_wrapper");
    if (!wrapper || !sidebar) return;

    if (!document.querySelector(".sp-mobile-backdrop")) {
        var backdrop = document.createElement("div");
        backdrop.className = "sp-mobile-backdrop";
        backdrop.addEventListener("click", function () {
            wrapper.classList.remove("nav-open");
        });
        wrapper.appendChild(backdrop);
    }

    if (!document.querySelector(".sp-bottom-nav")) {
        var path = window.location.pathname;
        var isHome = path === "/dashboard/" || path === "/dashboard/home/";
        var isMatrimonial = path.indexOf("/dashboard/matrimonial") === 0 || path.indexOf("/dashboard/my_profile") === 0;
        var isNewspaper = path.indexOf("/dashboard/newspaper") === 0;
        var isDirectory = path.indexOf("/dashboard/directory") === 0;

        var nav = document.createElement("nav");
        nav.className = "sp-bottom-nav";
        nav.setAttribute("aria-label", "Mobile navigation");
        nav.innerHTML =
            '<a href="/dashboard/" class="sp-bottom-nav__item ' + (isHome ? 'is-active' : '') + '"><i class="bx bxs-home-circle"></i><span>Home</span></a>' +
            '<a href="/dashboard/matrimonial/" class="sp-bottom-nav__item ' + (isMatrimonial ? 'is-active' : '') + '"><i class="bx bxs-heart"></i><span>Matrimonial</span></a>' +
            '<a href="/dashboard/newspaper/" class="sp-bottom-nav__item ' + (isNewspaper ? 'is-active' : '') + '"><i class="bx bxs-news"></i><span>Paper</span></a>' +
            '<a href="/dashboard/directory/" class="sp-bottom-nav__item ' + (isDirectory ? 'is-active' : '') + '"><i class="bx bxs-contact"></i><span>Directory</span></a>' +
            '<button type="button" class="sp-bottom-nav__item" id="sp-bottom-more"><i class="bx bx-menu"></i><span>Menu</span></button>';
        document.body.appendChild(nav);

        var moreBtn = document.getElementById("sp-bottom-more");
        if (moreBtn) {
            moreBtn.addEventListener("click", function () {
                wrapper.classList.toggle("nav-open");
            });
        }
    }
});