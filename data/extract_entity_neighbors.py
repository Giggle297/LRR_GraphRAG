#!/usr/bin/env python3
"""
Extract predecessor and successor relationships for entities in learning paths.

Input files:
- data/raw/id2entity.txt: entity ID to name mapping
- data/raw/unique_learning_paths.txt: learning paths as comma-separated entity names

Output:
- data/processed/entity_neighbors.json: JSON with predecessor/successor relationships
"""

import json
import logging
import os
import sys
from typing import Dict, List, Set, Tuple

# Configure logging
logging.basicConfig(level=logging.INFO, format='%(levelname)s: %(message)s')
logger = logging.getLogger(__name__)


def parse_id2entity(filepath: str) -> Tuple[Dict[str, int], Dict[int, str]]:
    """
    Parse id2entity.txt file.

    Format: index→entityID\tentityName
    Example: "1→1\tAI Basics"

    Returns:
        entity_name_to_id: dictionary mapping entity name to entity ID
        entity_id_to_name: dictionary mapping entity ID to entity name
    """
    entity_name_to_id = {}
    entity_id_to_name = {}

    try:
        with open(filepath, 'r', encoding='utf-8') as f:
            for line_num, line in enumerate(f, 1):
                line = line.strip()
                if not line:
                    continue

                # Parse format: index→entityID\tentityName
                # Some lines may have trailing whitespace or special characters
                parts = line.split('\t')
                if len(parts) < 2:
                    logger.warning(f"Line {line_num}: invalid format, skipping: {line}")
                    continue

                # First part: index→entityID
                index_part = parts[0].strip()
                # Extract entity ID (after →)
                if '→' in index_part:
                    entity_id_str = index_part.split('→')[1].strip()
                else:
                    entity_id_str = index_part

                try:
                    entity_id = int(entity_id_str)
                except ValueError:
                    logger.warning(f"Line {line_num}: invalid entity ID '{entity_id_str}', skipping")
                    continue

                # Second part: entity name
                entity_name = parts[1].strip()

                # Store mappings
                entity_name_to_id[entity_name] = entity_id
                entity_id_to_name[entity_id] = entity_name

        logger.info(f"Parsed {len(entity_id_to_name)} entities from {filepath}")
        return entity_name_to_id, entity_id_to_name

    except Exception as e:
        logger.error(f"Error parsing {filepath}: {e}")
        raise


def parse_learning_paths(filepath: str) -> List[List[str]]:
    """
    Parse unique_learning_paths.txt file.

    Format: each line contains comma-separated entity names
    Example: "AI Basics, Problem Solving, Search Algorithms"

    Returns:
        List of lists, where each inner list is a learning path of entity names
    """
    learning_paths = []

    try:
        with open(filepath, 'r', encoding='utf-8') as f:
            for line_num, line in enumerate(f, 1):
                line = line.strip()
                if not line:
                    continue

                # Split by comma and strip whitespace
                entities = [entity.strip() for entity in line.split(',')]
                # Filter out empty strings (in case of trailing commas)
                entities = [entity for entity in entities if entity]

                if entities:
                    learning_paths.append(entities)
                else:
                    logger.warning(f"Line {line_num}: empty path after cleaning, skipping")

        logger.info(f"Parsed {len(learning_paths)} learning paths from {filepath}")
        return learning_paths

    except Exception as e:
        logger.error(f"Error parsing {filepath}: {e}")
        raise


def extract_neighbors(
    entity_name_to_id: Dict[str, int],
    entity_id_to_name: Dict[int, str],
    learning_paths: List[List[str]]
) -> Dict:
    """
    Extract predecessor and successor relationships from learning paths.

    Args:
        entity_name_to_id: mapping from entity name to ID
        entity_id_to_name: mapping from entity ID to name
        learning_paths: list of learning paths (each path is list of entity names)

    Returns:
        Dictionary with entity ID as key and neighbor information as value
    """
    # Initialize data structures
    predecessors = {entity_id: set() for entity_id in entity_id_to_name}
    successors = {entity_id: set() for entity_id in entity_id_to_name}

    missing_entities = set()

    for path_idx, path in enumerate(learning_paths, 1):
        # Convert entity names to IDs, skipping missing entities
        path_ids = []
        for entity_name in path:
            if entity_name in entity_name_to_id:
                path_ids.append(entity_name_to_id[entity_name])
            else:
                missing_entities.add(entity_name)
                logger.debug(f"Path {path_idx}: entity '{entity_name}' not found in mapping, skipping")

        # Extract relationships for this path
        for i, entity_id in enumerate(path_ids):
            # Predecessor (entity before current in path)
            if i > 0:
                pred_id = path_ids[i-1]
                pred_name = entity_id_to_name[pred_id]
                predecessors[entity_id].add((pred_id, pred_name))

            # Successor (entity after current in path)
            if i < len(path_ids) - 1:
                succ_id = path_ids[i+1]
                succ_name = entity_id_to_name[succ_id]
                successors[entity_id].add((succ_id, succ_name))

    # Log missing entities summary
    if missing_entities:
        logger.warning(f"Found {len(missing_entities)} entity names in paths not in mapping")
        logger.debug(f"Missing entities: {sorted(missing_entities)}")

    # Build final result dictionary
    result = {}
    for entity_id in sorted(entity_id_to_name.keys()):
        # Convert sets to sorted lists of dictionaries
        pred_list = [
            {"id": pred_id, "name": pred_name}
            for pred_id, pred_name in sorted(predecessors[entity_id])
        ]
        succ_list = [
            {"id": succ_id, "name": succ_name}
            for succ_id, succ_name in sorted(successors[entity_id])
        ]

        result[str(entity_id)] = {
            "entity_id": entity_id,
            "entity_name": entity_id_to_name[entity_id],
            "predecessors": pred_list,
            "successors": succ_list
        }

    logger.info(f"Extracted relationships for {len(result)} entities")
    return result


def save_to_json(data: Dict, output_path: str) -> None:
    """
    Save data to JSON file with pretty formatting.

    Args:
        data: dictionary to save
        output_path: path to output JSON file
    """
    try:
        # Ensure output directory exists
        os.makedirs(os.path.dirname(output_path), exist_ok=True)

        with open(output_path, 'w', encoding='utf-8') as f:
            json.dump(data, f, indent=2, ensure_ascii=False)

        logger.info(f"Saved results to {output_path}")

    except Exception as e:
        logger.error(f"Error saving JSON to {output_path}: {e}")
        raise


def main():
    """Main execution function."""
    # File paths
    base_dir = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    id2entity_path = os.path.join(base_dir, "data", "raw", "id2entity.txt")
    learning_paths_path = os.path.join(base_dir, "data", "raw", "unique_learning_paths.txt")
    output_path = os.path.join(base_dir, "data", "processed", "entity_neighbors.json")

    logger.info("Starting entity neighbor extraction...")

    try:
        # Parse input files
        logger.info(f"Parsing entity mapping from {id2entity_path}")
        entity_name_to_id, entity_id_to_name = parse_id2entity(id2entity_path)

        logger.info(f"Parsing learning paths from {learning_paths_path}")
        learning_paths = parse_learning_paths(learning_paths_path)

        # Extract neighbor relationships
        logger.info("Extracting predecessor/successor relationships...")
        neighbors_data = extract_neighbors(entity_name_to_id, entity_id_to_name, learning_paths)

        # Save results
        logger.info(f"Saving results to {output_path}")
        save_to_json(neighbors_data, output_path)

        # Summary
        total_entities = len(neighbors_data)
        entities_with_predecessors = sum(1 for v in neighbors_data.values() if v["predecessors"])
        entities_with_successors = sum(1 for v in neighbors_data.values() if v["successors"])

        logger.info(f"Extraction complete!")
        logger.info(f"Total entities: {total_entities}")
        logger.info(f"Entities with predecessors: {entities_with_predecessors}")
        logger.info(f"Entities with successors: {entities_with_successors}")

    except Exception as e:
        logger.error(f"Extraction failed: {e}")
        sys.exit(1)


if __name__ == "__main__":
    main()