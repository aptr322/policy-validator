#!/usr/bin/env python3
"""
SHACL → SMT-LIB2 Converter
============================
Reads a SHACL shapes graph (Turtle) and generates equivalent SMT-LIB2 formulas.

Supported SHACL constraint components:
  sh:minInclusive  →  (assert (>= var value))
  sh:maxInclusive  →  (assert (<= var value))
  sh:minExclusive  →  (assert (>  var value))
  sh:maxExclusive  →  (assert (<  var value))
  sh:hasValue      →  (assert (= var value))
  sh:minCount      →  (variable must be declared)
  sh:datatype      →  determines SMT sort (Int, Real, Bool)
  sh:in            →  (assert (or (= var v1) (= var v2) ...))
  sh:pattern       →  [not supported - noted in comments]
"""

from rdflib import Graph, Namespace, Literal, URIRef
from rdflib.namespace import RDF, XSD
import sys
import re

SH = Namespace("http://www.w3.org/ns/shacl#")


def local_name(uri):
    """Extract local name from a URI: http://example.org/loan#ownerAge → ownerAge"""
    s = str(uri)
    for sep in ['#', '/']:
        if sep in s:
            s = s.rsplit(sep, 1)[-1]
    return s


def to_smt_name(path_uri):
    """Convert a property URI to a valid SMT-LIB variable name."""
    name = local_name(path_uri)
    # Convert camelCase to snake_case
    name = re.sub(r'(?<!^)(?=[A-Z])', '_', name).lower()
    return name


def infer_smt_sort(g, prop_node):
    """Infer the SMT sort from SHACL datatype or hasValue."""
    # Check explicit datatype
    datatype = g.value(prop_node, SH.datatype)
    if datatype:
        dt = str(datatype)
        if 'integer' in dt or 'int' in dt:
            return 'Int'
        elif 'decimal' in dt or 'float' in dt or 'double' in dt:
            return 'Real'
        elif 'boolean' in dt:
            return 'Bool'
        elif 'string' in dt:
            return 'String'

    # Infer from hasValue
    has_value = g.value(prop_node, SH.hasValue)
    if has_value is not None:
        if isinstance(has_value, Literal):
            if has_value.datatype == XSD.boolean or str(has_value).lower() in ('true', 'false'):
                return 'Bool'
            elif has_value.datatype in (XSD.integer, XSD.int):
                return 'Int'
            elif has_value.datatype in (XSD.decimal, XSD.float, XSD.double):
                return 'Real'
        return 'Bool'  # bare true/false

    # Infer from numeric constraints
    for pred in [SH.minInclusive, SH.maxInclusive, SH.minExclusive, SH.maxExclusive]:
        val = g.value(prop_node, pred)
        if val is not None:
            if isinstance(val, Literal):
                if val.datatype in (XSD.decimal, XSD.float, XSD.double):
                    return 'Real'
            return 'Int'  # default numeric

    return 'Int'  # fallback


def literal_to_smt(value, sort):
    """Convert an RDF literal to SMT-LIB value string."""
    s = str(value).lower() if sort == 'Bool' else str(value)
    if sort == 'Real' and '.' not in s:
        s = s + '.0'
    return s


def convert_shacl_to_smt(shacl_file, output_file=None):
    """Main conversion: SHACL Turtle → SMT-LIB2."""
    g = Graph()
    g.parse(shacl_file, format='turtle')

    lines = []
    lines.append('; ' + '=' * 60)
    lines.append('; AUTO-GENERATED from SHACL: ' + shacl_file)
    lines.append('; ' + '=' * 60)
    lines.append('')

    # Find all NodeShapes
    for shape in g.subjects(RDF.type, SH.NodeShape):
        shape_label = g.value(shape, URIRef('http://www.w3.org/2000/01/rdf-schema#label'))
        if shape_label:
            lines.append(f'; Regulation: {shape_label}')

        target = g.value(shape, SH.targetClass)
        if target:
            lines.append(f'; Target: {local_name(target)}')
        lines.append('')

        # Collect all property shapes
        declarations = []
        assertions = []

        for prop_node in g.objects(shape, SH.property):
            path = g.value(prop_node, SH.path)
            if not path:
                continue

            var_name = to_smt_name(path)
            smt_sort = infer_smt_sort(g, prop_node)
            message = g.value(prop_node, SH.message)
            msg_str = str(message) if message else f"Constraint on {var_name}"

            # Declaration
            declarations.append((var_name, smt_sort))

            # --- Generate constraints ---

            # sh:hasValue
            has_value = g.value(prop_node, SH.hasValue)
            if has_value is not None:
                val = literal_to_smt(has_value, smt_sort)
                assertions.append((msg_str, f'(assert (= {var_name} {val}))'))

            # sh:minInclusive
            min_inc = g.value(prop_node, SH.minInclusive)
            if min_inc is not None:
                val = literal_to_smt(min_inc, smt_sort)
                assertions.append((msg_str, f'(assert (>= {var_name} {val}))'))

            # sh:maxInclusive
            max_inc = g.value(prop_node, SH.maxInclusive)
            if max_inc is not None:
                val = literal_to_smt(max_inc, smt_sort)
                assertions.append((msg_str, f'(assert (<= {var_name} {val}))'))

            # sh:minExclusive
            min_exc = g.value(prop_node, SH.minExclusive)
            if min_exc is not None:
                val = literal_to_smt(min_exc, smt_sort)
                assertions.append((msg_str, f'(assert (> {var_name} {val}))'))

            # sh:maxExclusive
            max_exc = g.value(prop_node, SH.maxExclusive)
            if max_exc is not None:
                val = literal_to_smt(max_exc, smt_sort)
                assertions.append((msg_str, f'(assert (< {var_name} {val}))'))

            # sh:in (enumeration)
            in_list = g.value(prop_node, SH['in'])
            if in_list:
                values = list(g.items(in_list))
                or_clauses = ' '.join(f'(= {var_name} {literal_to_smt(v, smt_sort)})' for v in values)
                assertions.append((msg_str, f'(assert (or {or_clauses}))'))

        # --- Output declarations ---
        lines.append('; --- Variable Declarations ---')
        seen = set()
        for var_name, smt_sort in declarations:
            if var_name not in seen:
                lines.append(f'(declare-const {var_name} {smt_sort})')
                seen.add(var_name)
        lines.append('')

        # --- Output assertions ---
        lines.append('; --- Regulation Rules ---')
        for msg, assertion in assertions:
            lines.append(f'; {msg}')
            lines.append(assertion)
            lines.append('')

    smt_text = '\n'.join(lines)

    if output_file:
        with open(output_file, 'w') as f:
            f.write(smt_text)
        print(f"Generated: {output_file}")
        print(f"  {len(declarations)} variables, {len(assertions)} constraints")
    else:
        print(smt_text)

    return smt_text


if __name__ == '__main__':
    shacl_file = sys.argv[1] if len(sys.argv) > 1 else 'regulation.shacl.ttl'
    output_file = sys.argv[2] if len(sys.argv) > 2 else None

    convert_shacl_to_smt(shacl_file, output_file)
