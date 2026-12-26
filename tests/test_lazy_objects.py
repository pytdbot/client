import copy
import pickle

import pytest

from pytdbot import types, utils
from pytdbot.types.td_types import TlObject

TL_TYPES = [
    value
    for value in vars(types).values()
    if isinstance(value, type) and issubclass(value, TlObject) and value._fields
]


def test_no_field_is_hidden_by_a_class_attribute():
    # A field is decoded only when the normal attribute lookup fails, so a
    # method or a property with the same name would silently replace it
    assert len(TL_TYPES) > 1000
    hidden = [
        f"{tl_type.__name__}.{name}"
        for tl_type in TL_TYPES
        for name in (*tl_type._fields, "extra_id")
        if hasattr(tl_type, name)
    ]
    assert not hidden


def test_every_type_can_be_decoded_without_its_fields():
    for tl_type in TL_TYPES:
        data = {"@type": tl_type.getType()}
        lazy, decoded = tl_type.from_dict(data), tl_type.from_dict(data)
        fields = decoded.to_dict()
        assert "_raw" not in vars(decoded)
        for name, (key, _, _) in tl_type._fields.items():
            assert getattr(lazy, name) == getattr(decoded, name) == fields[key]


def make_message():
    return {
        "@type": "message",
        "id": 7,
        "media_album_id": "9223372036854775807",
        "sender_id": {"@type": "messageSenderUser", "user_id": 5},
        "content": {
            "@type": "messageText",
            "text": {"@type": "formattedText", "text": "hi", "entities": []},
        },
        "@extra": {"id": "x"},
    }


def test_fields_are_decoded_once_and_do_not_change_the_source():
    data = make_message()
    original = copy.deepcopy(data)
    client = object()
    message = utils.dict_to_obj(data, client)

    assert message.media_album_id == 9223372036854775807
    assert message.content is message.content
    assert message["content"] is message.content
    assert message.content.text._client is client
    assert message.text == "hi"
    assert message.from_id == 5
    assert message.extra_id == {"id": "x"}
    assert data == original


def test_assigned_fields_win_over_received_data():
    message = utils.dict_to_obj(make_message())
    message.id = 8
    message["chat_id"] = 9
    assert message.to_dict()["id"] == 8
    assert message.to_dict()["chat_id"] == 9
    assert (message.id, message.chat_id) == (8, 9)


@pytest.mark.parametrize(
    "duplicate", [copy.copy, copy.deepcopy, lambda x: pickle.loads(pickle.dumps(x))]
)
def test_undecoded_objects_can_be_copied(duplicate):
    message = duplicate(utils.dict_to_obj(make_message()))
    assert message.text == "hi"
    assert not hasattr(message, "missing")
    with pytest.raises(AttributeError, match="'Message' object has no attribute 'no'"):
        message.no
    with pytest.raises(KeyError):
        message["no"]


def test_encode_request_matches_obj_to_dict():
    class Text(str):
        def to_dict(self):
            return {"@type": "custom", "text": str(self)}

    request = {
        "@type": "sendMessage",
        "message": utils.dict_to_obj(make_message()),
        "options": types.MessageSendOptions(disable_notification=True),
        "items": [types.TestString(value="é"), Text("x"), b"\x00\xff", None, 1.5],
    }
    assert utils.json_loads(utils.encode_request(request)) == utils.obj_to_dict(request)


def test_undecoded_objects_have_every_field_in_their_dict():
    # Handlers check fields with "name in update.__dict__" and set their own
    for tl_type in TL_TYPES:
        names = {*tl_type._fields, "extra_id"}
        assert set(vars(tl_type.from_dict({"@type": tl_type.getType()}))) == names

    message = utils.dict_to_obj(make_message())
    message.settings = {"active": True}
    assert "chat_id" in message.__dict__
    assert "sender_user_id" not in message.__dict__
    assert message.__dict__["id"] == 7
    assert message.settings == {"active": True}

    assert message.text == "hi"
    message.content.text.text = "bye"
    message.__dict__.pop("text")
    assert message.text == "bye"

    message.__dict__["id"] = 8
    assert message.id == message["id"] == message.to_dict()["id"] == 8
