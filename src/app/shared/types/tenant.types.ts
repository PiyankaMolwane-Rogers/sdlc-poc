export interface Tab {
  tab_id: number;
  name: string;
  ui_name: string;
  route: string;
  nav_id: number;
  tenant_id: number;
  tenant_url: string;
  is_enabled: boolean;
  help_url: string;
  input_span?: number;
}

export interface Navigation {
  updated_icon_name: string;
  selectedNav: string;
  isActive: boolean;
  nav_id: number;
  name: string;
  ui_name: string;
  icon_logo: string;
  route: string;
  description: string;
  is_enabled: boolean;
  tabs: Tab[];
  model_selection: string;
}

export interface Tenant {
  tenant_id: number;
  tenant_url: string;
  navigation: Navigation[];
  properties: any;
}

export interface LLMTask {
  task: string;
}
