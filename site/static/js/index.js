$(document).ready(function() {
    $.fancybox.defaults.loop = true;
    $("a:has(img)").not("#logo").attr({"data-fancybox": "gallery", "data-caption": function(i, val) {return $(this).children("img:first").attr("title")}});
    $('table').not('.non-datatable').DataTable(
        {"search": {"regex": true}});
    $('select').select2();
});
