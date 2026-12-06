
import { Node, nodeInputRule, mergeAttributes } from "@tiptap/core";
import { ReactNodeViewRenderer } from "@tiptap/react";
import VariableChip from "../src/components/VariableChip";

const variableInputRegex = /\{\{\s*[^{}]+?\s*\}\}$/;

const Variable = Node.create({
    name: "variable",
    group: "inline",
    inline: true,
    atom: true,

    addOptions() {
        return {
            onEditingChange: () => {}
        };
    },

    addAttributes() {
        return {
            name: {
                default: "",
                parseHTML: element => element.getAttribute("data-name"),
                renderHTML: attributes => ({
                    "data-name": attributes.name
                })
            },

            value: {
                default: "",
                parseHTML: element =>
                    element.getAttribute("data-value") || "",
                renderHTML: attributes => ({
                    "data-value": attributes.value ?? ""
                })
            }
        };
    },

    addInputRules() {
        return [
            nodeInputRule({
                find: variableInputRegex,
                type: this.type,
                getAttributes: match => ({
                    name: match[0].slice(2, -2).trim(),
                    value: ""
                })
            })
        ];
    },

    renderText({ node }) {
        return `{{${node.attrs.name}}}`;
    },

    parseHTML() {
        return [
            {
                tag: 'span[data-type="variable"]'
            }
        ];
    },

    renderHTML({ HTMLAttributes, node }) {
        return [
            "span",
            mergeAttributes(HTMLAttributes, {
                "data-type": "variable"
            }),
            `{{${node.attrs.name}}}`
        ];
    },

    addNodeView() {
        return ReactNodeViewRenderer(VariableChip);
    }
});

export default Variable;
