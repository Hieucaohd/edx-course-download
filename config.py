NEXT_BUTTON_CLASS = "next_button_class"
SPAN_SUB_TITLE_CLASS = "span_sub_title_class"

CONFIG_HTML_ELEMENT_CLASS_FOR_AUTO_BY_SELENIUM = {
    NEXT_BUTTON_CLASS: ".btn-icon.btn-icon-primary.btn-icon-md.next-button.text-dark.icon-hover",
    SPAN_SUB_TITLE_CLASS: "small normal-weight"
}

class HtmlElement:
    def __init__(self, class_value):
        self.class_value = class_value
    
    def get_selenium_class(self):
        class_name = "." + self.class_value
        return class_name.replace(" ", ".")
    
    def get_beautiful_soup_class(self):
        return self.class_value

class ConfigHtmlElementClass:
    NEXT_BUTTON_CLASS = "btn-icon btn-icon-primary btn-icon-md next-button text-dark icon-hover"
    NEXT_BUTTON_BOTTOM_CLASS = "next-button justify-content-center btn btn-outline-primary"
    SPAN_SUB_TITLE_CLASS = "small normal-weight"
    CANCEL_ADVERTISEMENT_BUTTON_CLASS = "btn-icon btn-icon-inverse-primary btn-icon-md pgn__modal-close-button"
    # BUTTON_EXPAND_SUB_TITLE_PANEL = "btn-icon btn-icon-primary btn-icon-md outline-sidebar-toggle-btn icon-hover"
    # BUTTON_EXPAND_SUB_TITLE_PANEL = "btn-icon btn-icon-primary btn-icon-md outline-sidebar-toggle-btn flex-shrink-0 text-dark bg-light-200 rounded-0"
    # BUTTON_EXPAND_SUB_TITLE_PANEL = "btn-icon btn-icon-primary btn-icon-md outline-sidebar-toggle-btn flex-shrink-0 text-dark bg-light-200 rounded-0"
    BUTTON_EXPAND_SUB_TITLE_PANEL = "btn-icon btn-icon-primary btn-icon-md outline-sidebar-toggle-btn icon-hover"
    
    @classmethod
    def get_selenium_class(cls, class_name):
        return HtmlElement(class_name).get_selenium_class()
    
    @classmethod
    def get_beautiful_soup_class(cls, class_name):
        return HtmlElement(class_name).get_beautiful_soup_class()
