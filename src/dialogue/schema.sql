CREATE TABLE dialogue_info (
    singleton INTEGER PRIMARY KEY CHECK(singleton=1),
    dialogue_id TEXT NOT NULL, schema_version INTEGER NOT NULL,
    rule_version TEXT NOT NULL, prompt_version TEXT NOT NULL,
    last_seq INTEGER NOT NULL DEFAULT 0 CHECK(last_seq>=0)
);
CREATE TABLE participants (
    id TEXT PRIMARY KEY NOT NULL, name TEXT NOT NULL, aliases TEXT NOT NULL,
    role TEXT NOT NULL CHECK(role IN ('human','llm','tool')), evidence TEXT NOT NULL
);
CREATE TABLE events (id TEXT PRIMARY KEY NOT NULL, name TEXT NOT NULL, evidence TEXT NOT NULL);
CREATE TABLE external_facts (
    id TEXT PRIMARY KEY NOT NULL, name TEXT NOT NULL, aliases TEXT NOT NULL,
    predicate TEXT NOT NULL, event_id TEXT REFERENCES events, evidence TEXT NOT NULL
);
CREATE TABLE targets (
    id TEXT PRIMARY KEY NOT NULL, subject_id TEXT, predicate TEXT NOT NULL,
    event_id TEXT REFERENCES events, evidence TEXT NOT NULL
);
CREATE UNIQUE INDEX target_meaning ON targets(ifnull(subject_id,''),predicate,ifnull(event_id,''));
CREATE TABLE messages (
    id TEXT PRIMARY KEY NOT NULL, seq INTEGER UNIQUE NOT NULL CHECK(seq>0 AND id='m'||seq),
    speaker_name TEXT NOT NULL, role TEXT NOT NULL CHECK(role IN ('human','llm','tool')),
    text TEXT NOT NULL, speaker_id TEXT REFERENCES participants,
    status TEXT NOT NULL CHECK(status IN ('pending','processed','failed')),
    failure_code TEXT, failure_reason TEXT,
    CHECK((status='failed') = (failure_reason IS NOT NULL)),
    CHECK((status='failed') = (failure_code IS NOT NULL)),
    CHECK((status='processed') = (speaker_id IS NOT NULL))
);
CREATE TABLE sentences (
    id TEXT PRIMARY KEY NOT NULL, origin TEXT NOT NULL CHECK(origin IN ('message','split','merge','rebuilt')),
    message_id TEXT REFERENCES messages, parent_id TEXT REFERENCES sentences,
    replaced_id TEXT UNIQUE REFERENCES sentences, speaker_id TEXT NOT NULL REFERENCES participants,
    spans TEXT NOT NULL, simple_text TEXT, formula TEXT,
    hearsay INTEGER NOT NULL CHECK(hearsay IN (0,1)), source_id TEXT,
    status TEXT NOT NULL CHECK(status IN ('new','split','simple','proposition','no_proposition','held','replaced')),
    hold_reason TEXT, read_item TEXT,
    waiting_for_limit INTEGER NOT NULL DEFAULT 0 CHECK(waiting_for_limit IN (0,1)),
    created_seq INTEGER NOT NULL REFERENCES messages(seq)
);
CREATE TABLE atoms (
    id TEXT PRIMARY KEY NOT NULL, label TEXT NOT NULL, subject_id TEXT,
    predicate TEXT NOT NULL, event_id TEXT REFERENCES events
);
CREATE UNIQUE INDEX atom_meaning ON atoms(ifnull(subject_id,''),predicate,ifnull(event_id,''));
CREATE TABLE merge_sources (
    merged_id TEXT NOT NULL REFERENCES sentences, position INTEGER NOT NULL,
    source_sentence_id TEXT NOT NULL REFERENCES sentences,
    PRIMARY KEY(merged_id,position), UNIQUE(merged_id,source_sentence_id)
);
CREATE TABLE fills (
    sentence_id TEXT NOT NULL REFERENCES sentences, from_sentence_id TEXT NOT NULL REFERENCES sentences,
    field TEXT NOT NULL CHECK(field IN ('subject','event','content')),
    PRIMARY KEY(sentence_id,from_sentence_id,field)
);
CREATE TABLE corrections (
    later_sentence_id TEXT NOT NULL REFERENCES sentences, earlier_sentence_id TEXT NOT NULL REFERENCES sentences,
    PRIMARY KEY(later_sentence_id,earlier_sentence_id)
);
CREATE TABLE sentence_atoms (
    sentence_id TEXT NOT NULL REFERENCES sentences, atom_id TEXT NOT NULL REFERENCES atoms,
    PRIMARY KEY(sentence_id,atom_id)
);
CREATE TABLE llm_calls (
    message_id TEXT NOT NULL REFERENCES messages, attempt INTEGER NOT NULL CHECK(attempt IN (1,2)),
    first_seq INTEGER NOT NULL, last_seq INTEGER NOT NULL, context_ids TEXT NOT NULL,
    request_hash TEXT NOT NULL, prompt_version TEXT NOT NULL, requested_model TEXT NOT NULL,
    response_model TEXT, options TEXT NOT NULL, raw_text TEXT, retry_errors TEXT NOT NULL,
    errors TEXT NOT NULL, new_predicates TEXT NOT NULL, call_error TEXT, final_read TEXT,
    final_held INTEGER CHECK(final_held IN (0,1)), PRIMARY KEY(message_id,attempt),
    CHECK((call_error IS NULL) = (raw_text IS NOT NULL))
);
CREATE TABLE user_edits (
    edit_seq INTEGER PRIMARY KEY, after_seq INTEGER NOT NULL CHECK(after_seq>=0),
    entity_kind TEXT NOT NULL, entity_id TEXT NOT NULL, operation TEXT NOT NULL,
    payload TEXT NOT NULL, evidence TEXT NOT NULL
);
