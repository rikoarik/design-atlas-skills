"use client";
import * as Select from "@radix-ui/react-select";
import { Check,ChevronDown,ChevronUp } from "lucide-react";

export type SelectOption={value:string;label:string;disabled?:boolean};
type Props={label:string;value:string;options:SelectOption[];onChange:(value:string)=>void;dark?:boolean;compact?:boolean;displayValue?:string};
const encode=(value:string)=>"atlas:"+value;
export function CustomSelect({label,value,options,onChange,dark=false,compact=false,displayValue}:Props){
 const current=options.find(o=>o.value===value);
 return <Select.Root value={current?encode(value):""} onValueChange={v=>{
   const option=options.find(o=>encode(o.value)===v);
   if(option&&!option.disabled)onChange(option.value);
 }}>
  <Select.Trigger aria-label={label} className={["custom-select-trigger",dark?"is-dark":"",compact?"is-compact":""].join(" ")}>
   <span className="custom-select-value"><Select.Value placeholder={label}>{current?(displayValue??current.label):undefined}</Select.Value></span>
   <Select.Icon asChild><ChevronDown className="custom-select-chevron" size={16} aria-hidden/></Select.Icon>
  </Select.Trigger>
  <Select.Portal>
   <Select.Content position="popper" align="start" sideOffset={6} collisionPadding={12} className="custom-select-menu" data-tone={dark?"dark":"light"} data-lenis-prevent>
    <Select.ScrollUpButton className="custom-select-scroll"><ChevronUp size={15} aria-hidden/></Select.ScrollUpButton>
    <Select.Viewport className="custom-select-viewport">
     {options.map(o=><Select.Item key={o.value} value={encode(o.value)} disabled={o.disabled} textValue={o.label} className="custom-select-option">
      <Select.ItemText>{o.label}</Select.ItemText>
      <Select.ItemIndicator className="custom-select-check"><Check size={16} aria-hidden/></Select.ItemIndicator>
     </Select.Item>)}
    </Select.Viewport>
    <Select.ScrollDownButton className="custom-select-scroll"><ChevronDown size={15} aria-hidden/></Select.ScrollDownButton>
   </Select.Content>
  </Select.Portal>
 </Select.Root>;
}
