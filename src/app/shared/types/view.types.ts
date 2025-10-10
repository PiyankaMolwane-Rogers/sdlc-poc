export interface Item {
  item_id: number;
  col_span: number;
  field_name: string;
  label: string;
  placeholder: string;
  type: string;
  display_type: string;
  datatype: string;
  value: any;
  default_value: string;
  action_type: string;
  action?: string;
  is_required: boolean;
  min_val: number;
  max_val: number;
  dependent_on: string;
  settings?: any;
  action_version?: number;
  model_selected?: string;
  regex?: string;
}
export interface Row {
  row: number;
  items: Item[];
}
export interface View {
  tenant_id: number;
  nav_id: number;
  tab: {
    tab_id: number;
    rows: Row[];
  };
}
export interface Feedback {
  request_id: number;
  rating: number;
  feedback: string;
}

export interface Rating {
  request_id: number;
  rating: number;
}

export interface RequestItem {
  id: number;
  status: string;
}

export interface AttributeItem {
  id: number;
  attribute: string;
  value: string;
  description: string;
}

export interface CommitInput {
  id: string;
  owner: string;
  repo: string;
  branch: string;
  provider: string;
}
