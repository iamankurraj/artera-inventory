CONTACT_FOOTER = """
<div class="contact-footer">
  <div class="muted">
    For further assistance, please contact our support team.
  </div>
  <div class="contact-info">
    📧 <b>support@artera.com</b><br>
    📞 <b>+91-90000-00000</b>
  </div>
</div>
"""


def format_inventory_response(rows, part, region):
    """
    Renders inventory availability inside the chat UI.
    Provides a CTA to jump to the Parts section for reservation.
    """

    if not rows:
      return f"""
        <div class="inventory-response">
          <div class="title">No stock available</div>
          <div class="muted">
            I couldn’t find any <b>{part}</b> available in <b>{region}</b>.
          </div>
          {CONTACT_FOOTER}
        </div>
      """


    tiles_html = ""
    for r in rows:
        tiles_html += f"""
        <div class="inventory-tile">
          <div class="provider">{r['provider']}</div>
          <div class="qty">{r['quantity']} units available</div>
        </div>
        """

    return f"""
    <div class="inventory-response">
      <div class="title">
        {part.title()} availability in {region}
      </div>

      {tiles_html}

      <button class="primary chat-action"
        onclick="openFromChat(
          '{part.replace("'", "\\'")}',
          '{region.replace("'", "\\'")}'
        )">
        View & Reserve
      </button>


      <div class="muted">
        You’ll be redirected to the Parts section to complete the reservation.
      </div>
    </div>
    """


def format_provider_response(providers, region):
    """
    Renders provider list inside the chat UI.
    """

    if not providers:
        return f"""
        <div class="inventory-response">
          <div class="title">No providers found</div>
          <div class="muted">
            I couldn’t find any service providers in <b>{region}</b>.
          </div>
        </div>
        """

    tiles_html = ""
    for p in providers:
        tiles_html += f"""
        <div class="inventory-tile">
          <div class="provider">{p}</div>
        </div>
        """

    return f"""
    <div class="inventory-response">
      <div class="title">Service providers in {region}</div>
      {tiles_html}
    </div>
    """
