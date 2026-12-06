app_name = "fibersoft_print"
app_title = "Fibersoft Print Studio"
app_publisher = "Fibersoft"
app_description = "Smart drag and drop print designer with one-click printing"
app_email = "info@fibersoft.online"
app_license = "mit"
app_icon = "octicon octicon-file"
app_color = "#2563eb"

required_apps = ["frappe"]

app_include_js = "/assets/fibersoft_print/js/smart_print.js"
app_include_css = "/assets/fibersoft_print/css/smart_print.css"

extend_bootinfo = "fibersoft_print.api.boot"

jinja = {"methods": ["fibersoft_print.renderer.fibersoft_smart_print"]}

after_install = "fibersoft_print.install.after_install"
after_migrate = "fibersoft_print.install.after_migrate"
before_uninstall = "fibersoft_print.install.before_uninstall"
